"""
Scraper for Taiwan-related events on Peatix (peatix.com).

Peatix is Japan's largest event ticketing platform. This scraper searches
for Taiwan-related keywords and collects structured event data.
"""

import hashlib
import logging
import re
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Optional

from playwright.sync_api import sync_playwright, Page, TimeoutError as PWTimeout

from .base import BaseScraper, Event

logger = logging.getLogger(__name__)


# Peatix group links: absolute (https://peatix.com/group/123) or relative
# (/group/123). Numeric IDs only, so nav links like /group/browse are skipped.
_GROUP_HREF_RE = re.compile(r"(?:peatix\.com)?/group/\d+")

# Organizers with a custom channel link to their subdomain instead of
# /group/<id> (e.g. https://bigromanticent.peatix.com, https://ftip1993.peatix.com).
# Peatix's own subdomains (www, help, us-help-organizer, …) are not organizers.
_ORGANIZER_SUBDOMAIN_RE = re.compile(r"^https?://([a-z0-9-]+)\.peatix\.com/?$", re.I)
_NON_ORGANIZER_SUBDOMAINS = frozenset({"www", "help", "about", "blog", "section", "cdn", "api"})

# Event-page organizer card rendered by the Vue frontend (2026-11 layout). Until
# the event API answers, the link holds skeleton <span class="skb"> placeholders.
_ORGANIZER_CARD_SELECTOR = ".organizer-card__name-link"


def is_organizer_href(href: str | None) -> bool:
    """True for a Peatix organizer link: /group/<numeric id> or an organizer subdomain."""
    href = (href or "").strip()
    if _GROUP_HREF_RE.search(href):
        return True
    m = _ORGANIZER_SUBDOMAIN_RE.match(href)
    if not m:
        return False
    sub = m.group(1).lower()
    return sub not in _NON_ORGANIZER_SUBDOMAINS and "help" not in sub


def clean_organizer_name(text: str | None) -> str:
    """Collapse whitespace; reject empty or page-level text blobs (>100 chars)."""
    name = re.sub(r"\s+", " ", text or "").strip()
    return name if len(name) <= 100 else ""


def extract_organizer_from_page(page) -> str:
    """Organizer name from a rendered event page, or ''.

    Shared by the scraper and backfill_peatix_organizer.py so both read the
    page the same way.

    1. The organizer card (2026-11 layout). It is filled in after the event
       API answers, so wait briefly for the skeleton placeholders to go.
    2. Any organizer link: /group/<numeric id> or an organizer subdomain.
       Nav links such as /group/browse are skipped.
    3. The legacy .group-name class. A broad [class*='organizer'] match is
       not used: in the current layout it hits containers such as
       .follow-organizer-container whose text ("Stay informed") is not a name.
    """
    try:
        page.wait_for_function(
            "(sel) => { const e = document.querySelector(sel);"
            " return !!e && !e.querySelector('.skb') && e.innerText.trim().length > 0; }",
            arg=_ORGANIZER_CARD_SELECTOR,
            timeout=8000,
        )
    except PWTimeout:
        pass
    name = clean_organizer_name(_safe_text(page, _ORGANIZER_CARD_SELECTOR))
    if name:
        return name
    for _el in page.query_selector_all("a[href]"):
        if is_organizer_href(_el.get_attribute("href")):
            name = clean_organizer_name(_el.inner_text())
            if name:
                return name
    return clean_organizer_name(_safe_text(page, ".group-name"))


def format_organizer_line(organizer_name: str, description: str | None) -> str:
    """Return a '主催者: <name>' line for raw_description, or '' when the
    name is empty or already present in the description."""
    name = (organizer_name or "").strip()
    if not name or name in (description or ""):
        return ""
    return f"主催者: {name}\n\n"

SEARCH_URL = "https://peatix.com/search"
_JST = timezone(timedelta(hours=9))

# Peatix sometimes serves locale-prefixed URLs (e.g. /us/event/, /ja/event/) to
# headless browsers. These redirect to the homepage instead of the event page.
# Normalise to the canonical /event/{id} form before storing.
_PEATIX_LOCALE_RE = re.compile(
    r"(https://peatix\.com)/[a-z]{2,5}(?:-[A-Z]{2})?(/event/)"
)


def _normalize_peatix_url(url: str) -> str:
    """Strip locale prefix from Peatix URLs.

    https://peatix.com/us/event/123  →  https://peatix.com/event/123
    https://peatix.com/ja/event/123  →  https://peatix.com/event/123
    https://peatix.com/event/123     →  unchanged
    """
    return _PEATIX_LOCALE_RE.sub(r"\1\2", url)

# Keywords that suggest a Taiwan-related event in Tokyo
TAIWAN_KEYWORDS = [
    "台湾",
    "Taiwan",
    "臺灣",
    "台灣",
    "台北",
    "高雄",
    "台中",
    "台南",
    "花蓮",
    "宜蘭",
    "台東",
    "金門",
    "澎湖",
    "蘭嶼",
    "綠島",
    "新竹",
    "苗栗",
    "彰化",
    "南投",
    "嘉義",
    "屏東",
    "宜蘭",
    "桃園",
    "台北市",  # fix: missing comma (was concatenated with 高雄市)
    "高雄市",
    "台中市",
    "台南市",
    "台湾映画",
    "台湾映画祭",
    "台湾ドキュメンタリー",
    "台湾独立映画",
    "台湾料理",
    "台湾文化",
    "台湾音楽",
    "台湾フェス",
    "台湾祭",
    "台湾展",
    "台日",
    "日台",
    "台湾語",
    "台湾夜市",
    "台灣文學",
    "台湾文学",
    "台灣創作者",
    "台湾クリエイター",
    "台灣設計",
    "台湾デザイン",
    "台灣工藝",
    "台湾工芸",
    "台灣繪本",
    "台湾絵本",
    "台灣建築",
    "台湾建築",
]

# Only keep events whose start_date is within this window from today
DATE_LOOKBACK_DAYS = 90

# Events whose titles match any of these patterns are excluded — they contain
# 台北 only in a speaker bio / book title, not in the actual event content.
BLOCKED_TITLE_PATTERNS: frozenset[str] = frozenset([
    "Q-B-CONTINUED",
    "Soul Food Assassins",
    "人氣主題！🇹🇼台日交流",
])

# Events whose Peatix group/organizer name matches any of these patterns are excluded.
# Used for organizers who run social mixer events (聯誼/交流会) not suited for this radar.
BLOCKED_ORGANIZER_PATTERNS: frozenset[str] = frozenset([
    "台日交流会",
    "台日交流會",
    "日台交流会",
    "日台交流會",
    "アンダーバー東京国際交流",
    "UnderBar TOKYO",
])

# Canonical event categories for DB-driven organizer entries
_EVENT_CATEGORIES = frozenset([
    "movie", "performing_arts", "senses", "retail", "nature", "tech",
    "tourism", "lifestyle_food", "books_media", "gender", "geopolitics",
    "art", "lecture", "taiwan_japan", "business", "academic", "competition", "report",
])


def _looks_like_cookie_banner(text: str | None) -> bool:
    """True if text is the OneTrust cookie-consent wall, not real event content."""
    if not text:
        return False
    return text.strip().lower().startswith("about cookies on this site")


def _safe_text(page: Page, selector: str) -> Optional[str]:
    try:
        el = page.query_selector(selector)
        return el.inner_text().strip() if el else None
    except Exception:
        return None


_PRICE_LABEL_RE = re.compile(
    r"(?:^|[\s【\[（(・●■★◆◇※\-–—])"
    r"(?:参加費|料金|入場料|入場|チケット|費用)"
    r"[】\]）)\s]*"
    r"(?:[:：|｜]\s*|\s+|(?=無料|無償|[0-9０-９¥￥]))"
    r"(?P<value>[^\n]{1,120})",
    re.IGNORECASE,
)
_PRICE_SIGNAL_RE = re.compile(r"無料|無償|円|¥|￥|JPY", re.IGNORECASE)
_PRICE_GENERIC_RE = re.compile(r"^(?:参加費|料金|入場料|入場|チケット|費用|価格)$")


def _is_generic_price_text(text: str | None) -> bool:
    if not text:
        return False
    normalized = unicodedata.normalize("NFKC", text).strip(" \t\n\r:：|｜/")
    return bool(_PRICE_GENERIC_RE.fullmatch(normalized))


def _extract_price_from_text(text: str | None) -> Optional[str]:
    if not text:
        return None
    for raw_line in text.replace("\r", "\n").split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        match = _PRICE_LABEL_RE.search(line)
        if not match:
            continue
        value = match.group("value").strip(" \t　:：|｜/")
        if value and _PRICE_SIGNAL_RE.search(value):
            return value
    return None


def _extract_price_amount(price_text: str | None) -> Optional[int]:
    if not price_text:
        return None
    normalized = unicodedata.normalize("NFKC", price_text)
    if re.search(r"\d[\d,]*\s*(?:[~〜～\-ー]|から|より)\s*\d", normalized):
        return None
    amounts = re.findall(r"(?:¥\s*([0-9][0-9,]*)|([0-9][0-9,]*)\s*円)", normalized)
    parsed = {int((left or right).replace(",", "")) for left, right in amounts}
    if len(parsed) == 1:
        return parsed.pop()
    return None


def _derive_is_paid(price_text: str | None) -> Optional[bool]:
    if not price_text:
        return None
    normalized = unicodedata.normalize("NFKC", price_text)
    if re.search(r"円|¥|JPY", normalized, re.IGNORECASE):
        return True
    if re.search(r"無料|無償", normalized):
        return False
    return None


def _as_utc_midnight(value: datetime) -> datetime:
    return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)


def _as_utc_from_peatix_time(value: datetime, tz: timezone = _JST) -> datetime:
    return value.replace(tzinfo=tz).astimezone(timezone.utc)


def _parse_peatix_gmt_offset(raw: str | None) -> timezone:
    if not raw:
        return _JST
    match = re.fullmatch(r"GMT([+\-])(\d{2}):(\d{2})", raw.strip())
    if not match:
        return _JST
    sign = 1 if match.group(1) == "+" else -1
    return timezone(sign * timedelta(hours=int(match.group(2)), minutes=int(match.group(3))))


def _parse_peatix_date(raw: Optional[str]) -> Optional[datetime]:
    if not raw:
        return None
    raw = raw.strip()
    for fmt in (
        "%Y/%m/%d %H:%M",
        "%Y年%m月%d日 %H:%M",
        "%Y-%m-%dT%H:%M:%S",
    ):
        try:
            return _as_utc_from_peatix_time(datetime.strptime(raw, fmt))
        except ValueError:
            continue
    for fmt in (
        "%Y/%m/%d",
        "%Y年%m月%d日",
        # English formats used by Peatix (e.g. "Mon, May 12, 2025")
        "%a, %b %d, %Y",
        "%b %d, %Y",
    ):
        try:
            return _as_utc_midnight(datetime.strptime(raw, fmt))
        except ValueError:
            continue
    return None


def _extract_peatix_dates(page_text: str) -> tuple[Optional[datetime], Optional[datetime]]:
    """
    Extract start and end dates from Peatix page text.

    Peatix renders date/time like:
        DATE AND TIME
        Mon, May 12, 2025
        1:00 PM - 2:00 PM GMT+09:00

    Or for archive/replay events with a long sale window:
        DATE AND TIME
        Fri, Apr 24, 2026 - Wed, Mar 31, 2027
    """
    _WEEKDAY = r'(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)'
    _DATE = r'(?:' + _WEEKDAY + r'),\s+[A-Z][a-z]+\s+\d{1,2},\s+\d{4}'

    # First: try to match a date RANGE on one line: "Day, Mon DD, YYYY - Day, Mon DD, YYYY"
    range_match = re.search(
        r'(' + _DATE + r')\s*[-–]\s*(' + _DATE + r')',
        page_text
    )
    if range_match:
        start = _parse_peatix_date(range_match.group(1))
        end = _parse_peatix_date(range_match.group(2))
        if start and end:
            return start, end

    # Second: single date line, e.g. "Mon, May 12, 2025"
    date_match = re.search(
        r'(' + _DATE + r')',
        page_text
    )
    if not date_match:
        # Fallback 1: look for 開催日時-labelled date FIRST (avoids confusing
        # "申し込み開始" dates that appear earlier in the description body).
        # e.g. "開催日時：2026年6月13日（土）" → June 13, not April 25.
        kai_match = re.search(
            r'開催[日時：:]+\s*(\d{4}年\d{1,2}月\d{1,2}日)',
            page_text,
        )
        if kai_match:
            start = _parse_peatix_date(kai_match.group(1))
            return start, start
        # Fallback 2: first Japanese date in text (may be application/sale start
        # date rather than the actual event date — use only as last resort)
        jp_match = re.search(r'(\d{4}[年/]\d{1,2}[月/]\d{1,2}日?)', page_text)
        if jp_match:
            start = _parse_peatix_date(jp_match.group(1))
            return start, start
        return None, None

    date_str = date_match.group(1)  # e.g. "Mon, May 12, 2025"
    start = _parse_peatix_date(date_str)
    if not start:
        return None, None

    # Look for time range on the following lines: "1:00 PM - 2:00 PM"
    time_match = re.search(
        r'(\d{1,2}:\d{2}\s*[AP]M)\s*[-–]\s*'
        r'(\d{1,2}:\d{2}\s*[AP]M)(?:\s*(GMT[+\-]\d{2}:\d{2}))?',
        page_text[date_match.start():date_match.start() + 200]
    )
    if time_match:
        try:
            tz = _parse_peatix_gmt_offset(time_match.group(3))
            start_time = datetime.strptime(
                f"{date_str} {time_match.group(1).replace(' ', '')}", "%a, %b %d, %Y %I:%M%p"
            )
            end_time = datetime.strptime(
                f"{date_str} {time_match.group(2).replace(' ', '')}", "%a, %b %d, %Y %I:%M%p"
            )
            return _as_utc_from_peatix_time(start_time, tz), _as_utc_from_peatix_time(end_time, tz)
        except ValueError:
            pass

    # No time range found — same-day event; caller sets end_date = start_date
    return start, None


def _extract_peatix_business_hours(page_text: str, date_text: str | None = None) -> str | None:
    """
    Extract business hours (time range) from Peatix event page text.

    Supports:
    - English block: "DATE AND TIME\n\n...\n\n1:00 PM - 2:00 PM GMT+09:00"
    - Japanese block: "日時\n\nYYYY/M/D ...\n\n14:00 - 15:30 GMT+09:00"
    - Body label: "時　間｜14:00~15:30" or "時間：14:00-15:30"

    Returns the time range string (e.g., "14:00 - 15:30 GMT+09:00") or None.
    """
    # Pattern 1: English DATE AND TIME block with time range
    dt_match = re.search(
        r'DATE AND TIME.*?\n.*?\n.*?(\d{1,2}:\d{2}\s*[AP]M\s*[-–~]\s*\d{1,2}:\d{2}\s*[AP]M(?:\s*GMT[+\-]\d{2}:\d{2})?)',
        page_text,
        re.DOTALL | re.IGNORECASE
    )
    if dt_match:
        return dt_match.group(1).strip()

    # Pattern 2: Japanese 日時 block with time range
    jp_dt_match = re.search(
        r'日時.*?\n.*?\n.*?(\d{1,2}:\d{2}\s*[-–~]\s*\d{1,2}:\d{2}(?:\s*GMT[+\-]\d{2}:\d{2})?)',
        page_text,
        re.DOTALL
    )
    if jp_dt_match:
        return jp_dt_match.group(1).strip()

    # Pattern 3: Body label 時間｜ or 時　間｜ or 時間：
    time_label_match = re.search(
        r'時[　\s]*間[｜：:]+\s*(\d{1,2}:\d{2}\s*[~〜～\-–]\s*\d{1,2}:\d{2})',
        page_text
    )
    if time_label_match:
        return time_label_match.group(1).strip()

    # Fallback: if date_text provided (from CSS selector), try extracting time range from it
    if date_text:
        time_match = re.search(r'(\d{1,2}:\d{2}\s*[-–~]\s*\d{1,2}:\d{2})', date_text)
        if time_match:
            return time_match.group(1).strip()

    return None


def _extract_peatix_location_from_text(page_text: str) -> tuple[str | None, str | None]:
    """
    Extract location_name and location_address from Peatix event page text.

    Supports:
    - English block: "LOCATION\n\n<venue>\n\n<address>\n\nJapan"
    - Japanese block: "場所\n\n<venue>\n\n<address>\n\nJapan"

    Returns (location_name, location_address).
    Special handling: if "Online event" / "オンライン" detected, returns ("オンライン", "オンライン").
    """
    _ONLINE_MARKERS = re.compile(
        r'Online\s+event|オンライン|ONLINE|online event|ライブ配信|配信のみ',
        re.IGNORECASE,
    )

    # Check English LOCATION block for online events
    loc_online_m = re.search(r'LOCATION\n\n(Online\s+event|オンライン|ライブ配信)', page_text, re.IGNORECASE)
    if loc_online_m:
        return 'オンライン', 'オンライン'

    # Check Japanese 場所 block for online events
    jp_loc_online_m = re.search(r'場所\n\n(Online\s+event|オンライン|ライブ配信)', page_text, re.IGNORECASE)
    if jp_loc_online_m:
        return 'オンライン', 'オンライン'

    # Physical venue — English LOCATION block
    loc_block_m = re.search(r'LOCATION\n\n(.{3,100})\n\n([^\n]{3,200})', page_text)
    if loc_block_m:
        location_name = loc_block_m.group(1).strip()
        addr_candidate = loc_block_m.group(2).strip()
        # Skip generic country labels and accidental online markers
        if addr_candidate.lower() not in ('japan', 'online', 'オンライン'):
            return location_name, addr_candidate
        else:
            # Venue name present, but address is generic country label
            return location_name, None

    # Physical venue — Japanese 場所 block
    jp_loc_block_m = re.search(r'場所\n\n(.{3,100})\n\n([^\n]{3,200})', page_text)
    if jp_loc_block_m:
        location_name = jp_loc_block_m.group(1).strip()
        addr_candidate = jp_loc_block_m.group(2).strip()
        # Skip generic labels; 東京都 alone without ward/address is too broad (ignore)
        if addr_candidate not in ('Japan', 'japan', 'オンライン', '東京都', '東京都中央区'):
            # If address only has ward but no street (e.g., "中央区"), we need more detail
            # Accept it if it has street-level info (丁目 / 番地 / building name)
            if '丁目' in addr_candidate or '番地' in addr_candidate or len(addr_candidate) > 10:
                return location_name, addr_candidate
            else:
                # Too vague — return venue name only
                return location_name, None
        else:
            return location_name, None

    # No structured block found
    return None, None



def _is_before_cutoff(start_date: datetime, cutoff: datetime) -> bool:
    """Compare dates safely; naive values are treated as UTC (avoids TypeError)."""
    if start_date.tzinfo is None:
        start_date = start_date.replace(tzinfo=timezone.utc)
    if cutoff.tzinfo is None:
        cutoff = cutoff.replace(tzinfo=timezone.utc)
    return start_date < cutoff


class PeatixScraper(BaseScraper):
    """Scrapes Taiwan-related events from Peatix in Tokyo."""

    SOURCE_NAME = "peatix"

    def _load_db_organizers(self) -> list[dict]:
        """Load known Peatix organizer groups from research_sources (status=implemented).

        Returns list of dicts with keys: group_id, name, categories.
        Returns [] silently when DB is unavailable (dry-run or missing env vars).
        """
        try:
            from database import _get_client  # deferred import — DB not needed in dry-run
            client = _get_client()
            result = (
                client.table("research_sources")
                .select("id, name, url, category, source_profile")
                .eq("status", "implemented")
                .eq("agent_category", "peatix_organizer")
                .execute()
            )
        except Exception as exc:
            logger.debug("Skipping DB organizer load (DB unavailable): %s", exc)
            return []

        organizers: list[dict] = []
        for row in result.data or []:
            profile: dict = row.get("source_profile") or {}
            group_id = profile.get("group_id") or ""
            if not group_id:
                # Fallback: extract from URL https://peatix.com/group/{id}
                import re as _re
                m = _re.search(r"/group/([A-Za-z0-9_-]+)", row.get("url") or "")
                group_id = m.group(1) if m else ""
            if not group_id:
                continue
            raw_cat = row.get("category") or ""
            cats: list[str] = profile.get("categories") or (
                [raw_cat] if raw_cat in _EVENT_CATEGORIES else ["taiwan_japan"]
            )
            organizers.append({
                "group_id": group_id,
                "name": row.get("name") or group_id,
                "categories": cats,
            })
            logger.debug("DB Peatix organizer loaded: %s (%s)", group_id, row.get("name"))
        return organizers

    def _scrape_group_events(self, page: Page, group_id: str, cutoff: datetime) -> list[str]:
        """Return event URLs from a Peatix group's upcoming events page."""
        group_url = f"https://peatix.com/group/{group_id}/events"
        logger.info("Peatix group scrape: %s", group_url)
        try:
            page.goto(group_url, wait_until="networkidle", timeout=30_000)
        except PWTimeout:
            try:
                page.goto(group_url, wait_until="domcontentloaded", timeout=30_000)
            except Exception as exc:
                logger.warning("Peatix group page load failed for %s: %s", group_id, exc)
                return []
        anchors = page.query_selector_all("a[href*='/event/']")
        links: list[str] = []
        seen: set[str] = set()
        for a in anchors:
            href = a.get_attribute("href") or ""
            full = href if href.startswith("http") else f"https://peatix.com{href}"
            full = _normalize_peatix_url(full.split("?")[0])
            if full and full not in seen:
                seen.add(full)
                links.append(full)
        return links

    def scrape(self) -> list[Event]:
        events: list[Event] = []
        seen_urls: set[str] = set()

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                )
            )
            page = context.new_page()

            cutoff = datetime.now(timezone.utc) - timedelta(days=DATE_LOOKBACK_DAYS)

            for keyword in TAIWAN_KEYWORDS:
                links = self._search_events(page, keyword)
                for url in links:
                    if url in seen_urls:
                        continue
                    seen_urls.add(url)
                    try:
                        event = self._scrape_detail(page, url)
                        if event:
                            if event.start_date and _is_before_cutoff(event.start_date, cutoff):
                                logger.debug(
                                    "Peatix: skipping old event %s (%s)",
                                    event.name_ja,
                                    event.start_date.date(),
                                )
                            else:
                                events.append(event)
                        time.sleep(1.5)
                    except Exception as exc:
                        logger.exception("Peatix: failed to scrape %s: %s", url, exc)

            # --- DB-driven organizer groups (Layer 3) ---
            # Scrape events from known Taiwan-focused Peatix organizers directly,
            # without relying on keyword search. These are loaded from research_sources
            # (agent_category='peatix_organizer', status='implemented').
            organizers = self._load_db_organizers()
            if organizers:
                logger.info("Peatix: scraping %d DB organizer group(s)", len(organizers))
            for org in organizers:
                group_id = org["group_id"]
                org_links = self._scrape_group_events(page, group_id, cutoff)
                for url in org_links:
                    if url in seen_urls:
                        continue
                    seen_urls.add(url)
                    try:
                        event = self._scrape_detail(page, url)
                        if event:
                            # Override category with organizer's known categories
                            event.category = list(org["categories"])
                            if event.start_date and _is_before_cutoff(event.start_date, cutoff):
                                logger.debug(
                                    "Peatix org group: skipping old event %s (%s)",
                                    event.name_ja,
                                    event.start_date.date(),
                                )
                            else:
                                events.append(event)
                        time.sleep(1.5)
                    except Exception as exc:
                        logger.exception(
                            "Peatix: failed to scrape group %s event %s: %s",
                            group_id, url, exc,
                        )

            browser.close()

        logger.info("Peatix: collected %d events", len(events))
        return events

    def _search_events(self, page: Page, keyword: str) -> list[str]:
        """Search Peatix for keyword and return event detail URLs."""
        links: list[str] = []
        search_page = 1

        while search_page <= 20:  # Limit to 20 search result pages per keyword
            url = f"{SEARCH_URL}?q={keyword}&page={search_page}"
            logger.info("Peatix search: %s (page %d)", keyword, search_page)
            try:
                page.goto(url, wait_until="networkidle", timeout=30_000)
            except PWTimeout:
                page.goto(url, wait_until="domcontentloaded", timeout=30_000)

            # Peatix event cards typically have URLs like /event/XXXXXXX
            anchors = page.query_selector_all("a[href*='/event/']")
            page_links = []
            for a in anchors:
                href = a.get_attribute("href") or ""
                if not href or "peatix.com/event/" not in href and not href.startswith("/event/"):
                    continue
                full = href if href.startswith("http") else f"https://peatix.com{href}"
                # Strip query params and normalise locale prefix for dedup
                full = _normalize_peatix_url(full.split("?")[0])
                if full not in links:
                    page_links.append(full)

            if not page_links:
                break

            links.extend(page_links)
            search_page += 1
            time.sleep(1.0)

        return links

    def _scrape_detail(self, page: Page, url: str) -> Optional[Event]:
        """Extract structured data from a Peatix event detail page."""
        # Normalize locale-prefixed URLs: /us/event/ or /jp/event/ → /event/
        url = re.sub(r"^(https://peatix\.com)/[a-z]{2}/event/", r"\1/event/", url)
        try:
            page.goto(url, wait_until="networkidle", timeout=30_000)
        except PWTimeout:
            page.goto(url, wait_until="domcontentloaded", timeout=30_000)

        # --- Check if this is actually Taiwan-related ---
        page_text = page.inner_text("body") or ""
        # Layer 1 — active wait: give the React SPA time to render the real event
        # body so the OneTrust cookie-consent wall can't masquerade as the
        # description. Best-effort; passive guards below catch any failure.
        try:
            page.wait_for_selector(".event-description", state="visible", timeout=8000)
        except PWTimeout:
            pass
        # If the body text is still the cookie banner, the Taiwan keyword check
        # below would be unreliable — wait once more and re-read the body.
        if _looks_like_cookie_banner(page_text):
            try:
                page.wait_for_selector(".event-description", state="visible", timeout=5000)
            except PWTimeout:
                pass
            page_text = page.inner_text("body") or ""
        if not any(kw in page_text for kw in TAIWAN_KEYWORDS):
            logger.debug("Peatix: skipping non-Taiwan event %s", url)
            return None

        # False-positive guard: 台東区 is a Tokyo ward, not Taiwan.
        # Skip if the only Taiwan keyword hit is 台東 and the page also contains 台東区,
        # meaning 台東 appears solely as part of 台東区 with no other Taiwan signals.
        _TAIWAN_KW_NO_TAITO = [kw for kw in TAIWAN_KEYWORDS if kw != "台東"]
        if (
            "台東区" in page_text
            and not any(kw in page_text for kw in _TAIWAN_KW_NO_TAITO)
        ):
            logger.info("Peatix: only '\u53f0東区' (Tokyo ward) found, skipping: %s", url)
            return None

        # False-positive guard: 桃園区 is a Tokyo neighborhood (e.g. 桃園区民活動センター
        # in Nakano ward), not Taoyuan Taiwan.
        # Skip if 桃園 appears solely as part of 桃園区 with no other Taiwan signals.
        _TAIWAN_KW_NO_TAOYUAN = [kw for kw in TAIWAN_KEYWORDS if kw != "桃園"]
        if (
            "桃園区" in page_text
            and not any(kw in page_text for kw in _TAIWAN_KW_NO_TAOYUAN)
        ):
            logger.info("Peatix: only '桃園区' (Tokyo neighborhood) found, skipping: %s", url)
            return None

        # --- Title ---
        name_ja = (
            _safe_text(page, "h1.event-title")
            or _safe_text(page, "h1#title")
            or _safe_text(page, "h1")
        )
        if not name_ja:
            return None

        # Blocklist: skip events whose titles match known false-positive patterns.
        # We check name_ja (scraped title) so this fires before any translation.
        if any(pat in name_ja for pat in BLOCKED_TITLE_PATTERNS):
            logger.info("Peatix: blocked title pattern matched, skipping: %s", name_ja[:60])
            return None

        # Blocklist: skip events from organizers known to run social-mixer events.
        organizer_name = extract_organizer_from_page(page)
        if not organizer_name:
            logger.warning("Peatix: organizer not found: %s", url)
        if organizer_name and any(pat in organizer_name for pat in BLOCKED_ORGANIZER_PATTERNS):
            logger.info("Peatix: blocked organizer '%s', skipping: %s", organizer_name[:40], name_ja[:60])
            return None

        # --- Description ---
        description_ja = (
            _safe_text(page, ".event-description")
            or _safe_text(page, "#description")
            or _safe_text(page, ".description")
        )
        # Peatix injects section header text into the element (e.g. "Event description\n\n…")
        # Strip it so raw_description only contains actual event content.
        if description_ja:
            description_ja = re.sub(r'^Event\s+description\s*\n+', '', description_ja).strip() or None
        # Layer 2 — passive guard: never store the OneTrust cookie-consent wall as the
        # event body (it nulls out all downstream location/translation fields).
        if _looks_like_cookie_banner(description_ja):
            logger.warning("Peatix: description matched cookie banner, discarding: %s", url)
            description_ja = None

        # --- Date ---
        # Extract dates from full page text using regex (more reliable than CSS selectors
        # since Peatix uses English-format dates in a structured section, not a stable class)
        start_date, end_date = _extract_peatix_dates(page_text)
        # Also try CSS selectors as a fallback for the raw text snippet
        date_text = (
            _safe_text(page, ".event-date-time")
            or _safe_text(page, ".date-time")
            or _safe_text(page, "[class*='date-time']")
        )
        if not start_date and date_text:
            start_date = _parse_peatix_date(date_text)
            end_date = start_date

        # Extract the DATE AND TIME block from page_text so the annotator sees it
        # even if the event description body does not contain the date.
        date_block = ""
        dt_match = re.search(
            r'DATE AND TIME\s*\n(.{5,120})',
            page_text
        )
        if dt_match:
            date_block = f"DATE AND TIME: {dt_match.group(1).strip()}\n\n"

        # --- Location ---
        # Primary: LOCATION / 場所 block from page text (supports both English and Japanese)
        _ONLINE_MARKERS = re.compile(
            r'Online\s+event|オンライン|ONLINE|online event|ライブ配信|配信のみ',
            re.IGNORECASE,
        )
        location_name, location_address = _extract_peatix_location_from_text(page_text)
        is_confirmed_online = (location_name == 'オンライン')

        # CSS fallbacks — only for non-online events when text extraction returned nothing
        if not is_confirmed_online and not location_name:
            location_name = (
                _safe_text(page, ".venue-name")
                or _safe_text(page, "[class*='venue']")
            )
            if location_name:
                location_name = location_name.lstrip("：；:; \u3000会場所").strip() or None
        if not is_confirmed_online and not location_address:
            location_address = (
                _safe_text(page, ".venue-address")
                or _safe_text(page, "[class*='address']")
            )

        # Regex fallback for address (postal code or Tokyo address) — skip for online events
        if not is_confirmed_online and not location_address:
            addr_m = re.search(r'(?:〒\d{3}-\d{4}[^\n]*|東京都[^\s,，\n]{3,60})', page_text)
            if addr_m:
                location_address = addr_m.group(0).strip()

        # Final fallback: derive location_name from address, or detect online from body text
        if not location_name:
            if location_address:
                location_name = location_address
            elif _ONLINE_MARKERS.search(page_text):
                # Confirmed online via body text
                location_name = 'オンライン'
                location_address = 'オンライン'

        # Guard: location_address must never equal location_name (Sub-Venue Parent Address Rule)
        if location_address and location_address == location_name:
            location_address = None

        # Canonicalize: any online marker → standardize to 'オンライン', address = 'オンライン'
        if location_name and _ONLINE_MARKERS.search(location_name):
            location_name = 'オンライン'
            location_address = 'オンライン'

        # --- Business Hours (Time Range) ---
        business_hours = _extract_peatix_business_hours(page_text, date_text)

        # --- Price ---
        # Peatix shows "無料" or ticket prices
        price_text = _safe_text(page, ".ticket-price") or _safe_text(page, "[class*='price']")
        if not price_text or _is_generic_price_text(price_text):
            price_text = _extract_price_from_text(description_ja) or _extract_price_from_text(page_text)
        price_amount = _extract_price_amount(price_text)
        is_paid = _derive_is_paid(price_text)

        source_id = hashlib.md5(url.encode()).hexdigest()[:16]

        # Detect language from title (Peatix events are mostly Japanese)
        original_language = "ja"

        # Prepend date text to raw_description so the AI annotator always sees the date
        # even when the description body doesn't contain it
        date_prefix = ""
        if start_date:
            date_prefix = f"開催日時: {start_date.strftime('%Y年%m月%d日')}"
            if end_date and end_date != start_date:
                date_prefix += f"〜{end_date.strftime('%Y年%m月%d日')}"
            date_prefix += "\n\n"
        # Organizer comes from the page DOM (group link), not the body text.
        # Write it into raw_description so the annotator's organizer guard and
        # QA can see the evidence instead of discarding the value.
        organizer_line = format_organizer_line(organizer_name, description_ja)
        raw_desc_with_date = date_block + date_prefix + organizer_line + (description_ja or "")
        if not (description_ja or "").strip():
            logger.warning("Peatix: empty event body after guards (date-prefix only): %s", url)

        # Rule: single-day events must have end_date = start_date (never null)
        if start_date and end_date is None:
            end_date = start_date

        return Event(
            source_name=self.SOURCE_NAME,
            source_id=source_id,
            source_url=url,
            original_language=original_language,
            name_ja=name_ja,
            description_ja=description_ja,
            raw_title=name_ja,
            raw_description=raw_desc_with_date,
            start_date=start_date,
            end_date=end_date,
            organizer=organizer_name or None,
            location_name=location_name,
            location_address=location_address,
            business_hours=business_hours,
            is_paid=is_paid,
            price_info=price_text,
            price_amount=price_amount,
            category=["culture"],
        )

"""
Scraper for YPAM — 横浜国際舞台芸術ミーティング (Yokohama International Performing Arts Meeting).

Annual performing-arts platform in Yokohama. Each edition lives under its own
year directory and carries roughly 80-90 programmes (Direction / Showcase /
Exchange / Fringe / joint projects), a handful of them from Taiwan:

    https://ypam.jp/{edition}/program/index.html              all programmes
    https://ypam.jp/{edition}/program/index.html?q12=台湾     server-side country filter
    https://ypam.jp/{edition}/program/{code}/index.html       one programme (e.g. sc05)

Strategy:
  1. Find the live edition: try next year's directory, then this year's. The
     first one whose Taiwan-filtered listing answers 200 wins. Off-season (no
     listing yet, or every programme long finished) returns [].
  2. Read the Taiwan-filtered listing and collect programme codes from the raw
     HTML. Nothing but the code pattern is assumed about the markup.
  3. Fetch each programme page; keep it only when it carries the 台湾 country
     tag (link to ?q12=台湾), or mentions 台湾 when the page has no country tags.
  4. Dates are printed without a year ("2.12 Fri 19:00"). The weekday picks the
     year between edition-1 and edition, so a February edition and a
     November-December edition both resolve correctly.
  5. Venue, address, price, performers and translations are left to the
     annotator, which reads raw_description.

source_name: ypam
source_id  : ypam_{edition}_{code}     e.g. ypam_2027_sc05
source_url : https://ypam.jp/{edition}/program/{code}/index.html

Cadence: weekly (WEEKLY_SOURCES in main.py). One edition a year; the programme
is published about three months ahead and changes slowly. A weekly run costs
one listing request plus one request per Taiwan programme.

No Playwright needed — the listing and programme pages are static HTML.
"""

import logging
import re
import time
from datetime import date, datetime, timedelta, timezone
from typing import Optional
from urllib.parse import quote, unquote

import requests
from bs4 import BeautifulSoup

from .base import BaseScraper, Event

logger = logging.getLogger(__name__)

SOURCE_NAME = "ypam"
BASE_URL = "https://ypam.jp"
_TAIWAN_TAG = "台湾"

_JST = timezone(timedelta(hours=9))
_LOOKBACK_DAYS = 30        # keep programmes that ended up to 30 days ago
_REQUEST_DELAY_SEC = 0.8
_MAX_DESCRIPTION_CHARS = 6000
_MAX_PROGRAMMES = 40       # safety cap on detail fetches per run

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ja,en;q=0.9",
}

# Programme code as a path segment in any attribute value, absolute or relative
# to the listing: /2027/program/sc05/index.html , ./fr12/ , sc05/index.html
_CODE_RE = re.compile(
    r"""(?:["'(=/])(?:\.{1,2}/)*([a-z]{2,4}\d{2,3})/(?:index\.html)?(?=["'?#)\s]|$)""",
    re.IGNORECASE,
)
_HREF_RE = re.compile(r"""(?:href|onclick|data-[a-z-]+)\s*=\s*["']([^"']{1,160})["']""", re.IGNORECASE)

# "2.12 Fri", "2.12 Fri 19:00", "11.28 Sat" — month.day followed by an English weekday
_DATE_RE = re.compile(
    r"(?<![\d.])(\d{1,2})\.(\d{1,2})\s*[（(]?\s*(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\.?\s*[）)]?",
    re.IGNORECASE,
)
_WEEKDAYS = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}

# Site header line "YPAM2027: 2.5 Fri – 2.14 Sun" — the edition period, not this programme's
_EDITION_PERIOD_RE = re.compile(
    r"YPAM\s*20\d{2}\s*[:：]\s*\d{1,2}\.\d{1,2}\s*[A-Za-z]{3}\w*\s*[–—\-~〜～]\s*\d{1,2}\.\d{1,2}\s*[A-Za-z]{3}\w*"
)
_TITLE_SUFFIX_RE = re.compile(r"\s*[|｜\-–—]\s*YPAM.*$", re.IGNORECASE)
_TAIWAN_RE = re.compile(r"台[湾灣]|Taiwan", re.IGNORECASE)
_TYPE_LABELS = {
    "direction": "YPAMディレクション",
    "showcase": "YPAMショーケース",
    "exchange": "YPAMエクスチェンジ",
    "fringe": "YPAMフリンジ",
    "jointproject": "YPAM提携事業",
}


# Code prefixes seen on the 2027 edition (dry-run 2026-12-05); other types fall back to "YPAM".
_CODE_PREFIX_TYPES = {"sc": "showcase", "fr": "fringe"}


def listing_url(edition: int) -> str:
    return f"{BASE_URL}/{edition}/program/index.html?q12={quote(_TAIWAN_TAG)}"


def programme_url(edition: int, code: str) -> str:
    return f"{BASE_URL}/{edition}/program/{code}/index.html"


def extract_codes(html: str) -> list[str]:
    """Programme codes found anywhere in the listing HTML, in page order."""
    seen: dict[str, None] = {}
    for match in _CODE_RE.finditer(html):
        seen.setdefault(match.group(1).lower(), None)
    return list(seen)


def sample_link_targets(html: str, limit: int = 12) -> list[str]:
    """A few distinct link targets from the page, for the log when no code is found."""
    seen: dict[str, None] = {}
    for match in _HREF_RE.finditer(html):
        target = match.group(1)
        if "type=" in target or "q1" in target or target.startswith(("#", "mailto:")):
            continue
        seen.setdefault(target, None)
        if len(seen) >= limit:
            break
    return list(seen)


def resolve_date(edition: int, month: int, day: int, weekday: str) -> Optional[datetime]:
    """Pick the year (edition-1 or edition) on which month/day falls on the printed weekday."""
    wanted = _WEEKDAYS.get(weekday[:3].lower())
    for year in (edition, edition - 1):
        try:
            candidate = datetime(year, month, day)
        except ValueError:
            continue
        if wanted is None or candidate.weekday() == wanted:
            return candidate
    return None


def extract_dates(text: str, edition: int) -> tuple[Optional[datetime], Optional[datetime]]:
    """Earliest and latest programme date printed in the page text."""
    text = _EDITION_PERIOD_RE.sub(" ", text)
    dates = []
    for month, day, weekday in _DATE_RE.findall(text):
        resolved = resolve_date(edition, int(month), int(day), weekday)
        if resolved:
            dates.append(resolved)
    if not dates:
        return None, None
    return min(dates), max(dates)


def parse_programme(html: str, edition: int) -> dict:
    """Title, body text, dates, programme type and Taiwan relevance of one programme page."""
    soup = BeautifulSoup(html, "html.parser")

    # Country and type tags are filter links; read them before trimming the page.
    country_tags: list[str] = []
    programme_type = ""
    for a in soup.find_all("a", href=True):
        href = unquote(a["href"])
        m = re.search(r"[?&]q12=([^&#]+)", href)
        if m:
            country_tags.append(m.group(1))

    og_title = soup.find("meta", attrs={"property": "og:title"})
    title = (og_title.get("content", "") if og_title else "").strip()
    if not title and soup.title:
        title = soup.title.get_text(strip=True)
    title = _TITLE_SUFFIX_RE.sub("", title).strip()

    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "iframe"]):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup

    for a in main.find_all("a", href=True):
        m = re.search(r"[?&]type=([a-z]+)", a["href"])
        if m and m.group(1) in _TYPE_LABELS:
            programme_type = m.group(1)
            break

    if not title:
        h1 = main.find(["h1", "h2"])
        title = h1.get_text(" ", strip=True) if h1 else ""

    lines = [ln.strip() for ln in main.get_text("\n").splitlines()]
    body = "\n".join(ln for ln in lines if ln)
    body = _EDITION_PERIOD_RE.sub("", body).strip()

    start, end = extract_dates(body, edition)

    if country_tags:
        is_taiwan = any(_TAIWAN_TAG in tag for tag in country_tags)
    else:
        is_taiwan = bool(_TAIWAN_RE.search(body) or _TAIWAN_RE.search(title))

    return {
        "title": title,
        "body": body,
        "start_date": start,
        "end_date": end,
        "programme_type": programme_type,
        "is_taiwan": is_taiwan,
    }


class YpamScraper(BaseScraper):
    SOURCE_NAME = SOURCE_NAME

    def _fetch(self, url: str, retries: int = 1) -> Optional[str]:
        """Return the page HTML, or None on 404 / repeated failure."""
        for attempt in range(retries + 1):
            try:
                r = requests.get(url, headers=_HEADERS, timeout=20)
                if r.status_code == 404:
                    return None
                r.raise_for_status()
                r.encoding = "utf-8"
                return r.text
            except Exception as exc:
                logger.warning("YpamScraper: fetch error (%d/%d) %s: %s", attempt + 1, retries + 1, url, exc)
                if attempt < retries:
                    time.sleep(1.5)
        return None

    def _today(self) -> date:
        return datetime.now(_JST).date()

    def scrape(self) -> list[Event]:
        today = self._today()
        cutoff = today - timedelta(days=_LOOKBACK_DAYS)

        for edition in (today.year + 1, today.year):
            html = self._fetch(listing_url(edition))
            if not html:
                logger.info("YpamScraper: no programme listing for edition %d", edition)
                continue
            events = self._scrape_edition(edition, html, cutoff)
            if events:
                logger.info("YpamScraper: %d events total (edition %d)", len(events), edition)
                return events
            logger.info("YpamScraper: edition %d has no current Taiwan programmes", edition)

        # Annual platform: nothing to report between editions.
        logger.warning("YpamScraper: no current Taiwan programmes found (off-season?)")
        return []

    def _scrape_edition(self, edition: int, listing_html: str, cutoff: date) -> list[Event]:
        codes = extract_codes(listing_html)
        if not codes:
            logger.warning(
                "YpamScraper: listing for edition %d has no programme codes (markup changed?); "
                "%d bytes, sample link targets: %s",
                edition, len(listing_html), sample_link_targets(listing_html),
            )
            return []
        if len(codes) > _MAX_PROGRAMMES:
            # The country filter was ignored and the full list came back; the
            # per-page Taiwan check below still applies, so only cap the work.
            logger.warning(
                "YpamScraper: %d codes on the Taiwan listing, capping at %d", len(codes), _MAX_PROGRAMMES
            )
            codes = codes[:_MAX_PROGRAMMES]
        logger.info("YpamScraper: edition %d — %d programme codes on the Taiwan listing", edition, len(codes))

        events: list[Event] = []
        for code in codes:
            time.sleep(_REQUEST_DELAY_SEC)
            url = programme_url(edition, code)
            html = self._fetch(url)
            if not html:
                logger.warning("YpamScraper: could not fetch programme %s", url)
                continue
            prog = parse_programme(html, edition)
            if not prog["is_taiwan"]:
                logger.debug("YpamScraper: skipping non-Taiwan programme %s", code)
                continue
            if not prog["title"] or not prog["start_date"]:
                logger.warning(
                    "YpamScraper: programme %s skipped (title=%r, start_date=%r)",
                    code, prog["title"], prog["start_date"],
                )
                continue
            end_date = prog["end_date"] or prog["start_date"]
            if end_date.date() < cutoff:
                logger.debug("YpamScraper: programme %s ended %s, before cutoff", code, end_date.date())
                continue

            start = prog["start_date"]
            programme_type = prog["programme_type"] or _CODE_PREFIX_TYPES.get(code[:2], "")
            type_label = _TYPE_LABELS.get(programme_type, "YPAM")
            raw_title = f"{type_label}{edition}：{prog['title']}"
            when = start.strftime("%Y年%m月%d日")
            if end_date.date() != start.date():
                when += f"〜{end_date.strftime('%Y年%m月%d日')}"
            raw_description = (
                f"開催日時: {when}\n"
                f"YPAM{edition}（横浜国際舞台芸術ミーティング）{type_label}\n\n"
                + prog["body"][:_MAX_DESCRIPTION_CHARS]
            )

            events.append(
                Event(
                    source_name=SOURCE_NAME,
                    source_id=f"ypam_{edition}_{code}",
                    source_url=url,
                    official_url=url,
                    original_language="ja",
                    name_ja=raw_title,
                    raw_title=raw_title,
                    raw_description=raw_description,
                    start_date=start,
                    end_date=end_date,
                    location_prefectures=["神奈川県"],
                    category=["performing_arts"],
                )
            )
            logger.info("YpamScraper: event %s | %s | %s", start.date(), raw_title[:60], url)
        return events

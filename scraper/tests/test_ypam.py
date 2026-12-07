"""YPAM scraper: code discovery, weekday-based year resolution, Taiwan tag filter, off-season."""

import logging
from datetime import date, datetime

from sources import ypam
from sources.ypam import YpamScraper, extract_codes, extract_dates, parse_programme, resolve_date

LISTING = """
<html><body><header>YPAM2027: 2.5 Fri – 2.14 Sun</header>
<ul>
  <li onclick="location.href='../program/fr21/index.html'"><img src="/2027/documents/m_program/x.jpg">HER KITCHEN</li>
  <li><a href="/2027/program/sc05/index.html"><h3>パイワン動物園</h3></a>
      <a href="?type=showcase">YPAMショーケース</a><a href="?q12=%E5%8F%B0%E6%B9%BE">台湾</a></li>
  <li><a href="/2027/program/sc05/">dup</a></li>
  <li><a href="/2027/program/index.html?type=fringe">YPAMフリンジ</a></li>
</ul></body></html>
"""


def detail(title: str, tags: str, when: str, body: str = "作品の紹介文。") -> str:
    return f"""
<html><head><title>{title} | YPAM2027</title>
<meta property="og:title" content="{title}｜YPAM2027"></head>
<body><header>YPAM2027: 2.5 Fri – 2.14 Sun <a href="/2027/program/index.html?type=fringe">フリンジ</a></header>
<main><h1>{title}</h1>
<a href="/2027/program/index.html?type=showcase">YPAMショーケース</a>{tags}
<p>{when}</p><p>KAAT神奈川芸術劇場 ＜ホール＞</p><p>{body}</p></main>
<footer>© YPAM</footer></body></html>
"""


TAIWAN_TAG = '<a href="/2027/program/index.html?q12=%E5%8F%B0%E6%B9%BE">台湾</a>'
JAPAN_TAG = '<a href="/2027/program/index.html?q12=%E6%97%A5%E6%9C%AC">日本</a>'


def test_extract_codes_reads_paths_not_markup():
    assert extract_codes(LISTING) == ["fr21", "sc05"]
    assert extract_codes("<a href='/2027/program/index.html?type=fringe'>x</a>") == []
    relative = '<a href="sc05/index.html">a</a><a href="./fr12/">b</a><a href="../program/di03/index.html?x=1">c</a>'
    assert extract_codes(relative) == ["sc05", "fr12", "di03"]
    assert extract_codes('<img src="/2027/documents/m_program/content/sc05_7_0.jpg">') == []


def test_weekday_picks_the_year():
    # February edition: 2027-02-12 is a Friday.
    assert resolve_date(2027, 2, 12, "Fri") == datetime(2027, 2, 12)
    # Online platform opens the previous autumn: 2026-11-04 is a Wednesday.
    assert resolve_date(2027, 11, 4, "Wed") == datetime(2026, 11, 4)
    # December edition labelled with its own year: 2025-11-28 is a Friday.
    assert resolve_date(2025, 11, 28, "Fri") == datetime(2025, 11, 28)
    assert resolve_date(2027, 2, 30, "Fri") is None


def test_extract_dates_ignores_the_edition_period():
    text = "YPAM2027: 2.5 Fri – 2.14 Sun\n2.8 Mon 19:00\n2.10 Wed 14:00"
    assert extract_dates(text, 2027) == (datetime(2027, 2, 8), datetime(2027, 2, 10))
    assert extract_dates("日程未定 ver 2.12", 2027) == (None, None)


def test_parse_programme_title_dates_type_and_taiwan_tag():
    prog = parse_programme(detail("パイワン動物園", TAIWAN_TAG, "2.12 Fri 19:00"), 2027)
    assert prog["title"] == "パイワン動物園"
    assert prog["start_date"] == prog["end_date"] == datetime(2027, 2, 12)
    assert prog["programme_type"] == "showcase"
    assert prog["is_taiwan"] is True
    assert "作品の紹介文" in prog["body"] and "© YPAM" not in prog["body"]


def test_country_tag_wins_over_a_passing_mention():
    html = detail("別の作品", JAPAN_TAG, "2.6 Sat 18:00", body="過去に台湾でも上演された。")
    assert parse_programme(html, 2027)["is_taiwan"] is False


def _scraper(monkeypatch, pages: dict, today: date) -> YpamScraper:
    scraper = YpamScraper()
    monkeypatch.setattr(ypam, "_REQUEST_DELAY_SEC", 0)
    monkeypatch.setattr(scraper, "_today", lambda: today)
    monkeypatch.setattr(scraper, "_fetch", lambda url, **k: pages.get(url))
    return scraper


def test_scrape_builds_events_for_taiwan_programmes_only(monkeypatch):
    pages = {
        ypam.listing_url(2027): LISTING,
        ypam.programme_url(2027, "sc05"): detail("パイワン動物園", TAIWAN_TAG, "2.12 Fri 19:00"),
        ypam.programme_url(2027, "fr21"): detail("別の作品", JAPAN_TAG, "2.8 Mon – 2.10 Wed"),
    }
    events = _scraper(monkeypatch, pages, date(2026, 12, 5)).scrape()
    assert len(events) == 1
    ev = events[0]
    assert ev.source_name == "ypam"
    assert ev.source_id == "ypam_2027_sc05"
    assert ev.source_url == ev.official_url == "https://ypam.jp/2027/program/sc05/index.html"
    assert ev.raw_title == "YPAMショーケース2027：パイワン動物園"
    assert ev.start_date == ev.end_date == datetime(2027, 2, 12)
    assert ev.raw_description.startswith("開催日時: 2027年02月12日\n")
    assert ev.category == ["performing_arts"]


def test_type_label_falls_back_to_the_code_prefix(monkeypatch):
    html = detail("作品", TAIWAN_TAG, "2.8 Mon 19:00").replace(
        '<a href="/2027/program/index.html?type=showcase">YPAMショーケース</a>', ""
    )
    pages = {
        ypam.listing_url(2027): '<a href="fr28/index.html">x</a><a href="zz99/index.html">y</a>',
        ypam.programme_url(2027, "fr28"): html,
        ypam.programme_url(2027, "zz99"): html,
    }
    events = _scraper(monkeypatch, pages, date(2026, 12, 5)).scrape()
    assert [e.raw_title for e in events] == ["YPAMフリンジ2027：作品", "YPAM2027：作品"]


def test_falls_back_to_this_years_edition(monkeypatch):
    pages = {
        ypam.listing_url(2025): LISTING.replace("/2027/", "/2025/"),
        ypam.programme_url(2025, "sc05"): detail("作品", TAIWAN_TAG, "11.28 Fri 19:00"),
    }
    events = _scraper(monkeypatch, pages, date(2025, 11, 1)).scrape()
    assert [e.source_id for e in events] == ["ypam_2025_sc05"]
    assert events[0].start_date == datetime(2025, 11, 28)


def test_finished_edition_and_missing_listing_are_warnings(monkeypatch, caplog):
    pages = {
        ypam.listing_url(2027): LISTING,
        ypam.programme_url(2027, "sc05"): detail("パイワン動物園", TAIWAN_TAG, "2.12 Fri 19:00"),
    }
    with caplog.at_level(logging.DEBUG):
        assert _scraper(monkeypatch, pages, date(2027, 6, 1)).scrape() == []
        assert _scraper(monkeypatch, {}, date(2027, 6, 1)).scrape() == []
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert [r for r in caplog.records if "off-season" in r.getMessage()]


def test_listing_without_codes_warns_about_markup(monkeypatch, caplog):
    pages = {ypam.listing_url(2027): "<html><body>no cards</body></html>"}
    with caplog.at_level(logging.WARNING):
        assert _scraper(monkeypatch, pages, date(2026, 12, 5)).scrape() == []
    assert [r for r in caplog.records if "no programme codes" in r.getMessage()]


def test_registered_as_weekly():
    import main

    assert "ypam" in main.WEEKLY_SOURCES
    assert any(type(s).__name__ == "YpamScraper" for s in main.SCRAPERS)

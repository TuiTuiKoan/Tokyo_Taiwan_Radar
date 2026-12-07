"""Organizer capture: FTIP title rule, Peatix evidence line, annotator guard.

Reference: event 60dfab63 (ftip_729, "7/4例会:苑原俊明さん講演…") had no
organizer because the FTIP rule required both "例会" and "交流会" in the title,
and the annotator guard discards organizers that are not in the raw text.
"""
from annotator import _organizer_has_evidence
from sources.ftip import LOCATION_NAME, _resolve_organizer
from sources.peatix import (
    extract_organizer_from_page,
    _GROUP_HREF_RE,
    clean_organizer_name,
    format_organizer_line,
    is_organizer_href,
)


# --- FTIP ---------------------------------------------------------------

def test_ftip_reikai_title_without_kouryukai_is_ftip():
    title = "7/4例会:苑原俊明さん講演『先住民族の権利研究 ― 国際人権法からのアプローチ』ご案内"
    body = "苑原俊明さん(大東文化大学名誉教授、当会会員)講演"
    assert _resolve_organizer(title, body) == LOCATION_NAME


def test_ftip_toukai_title_is_ftip():
    assert _resolve_organizer("当会例会4/25(ハイブリッド)", "講演のご案内") == LOCATION_NAME


def test_ftip_explicit_shusai_in_body_wins():
    title = "10/10例会『同化の傷痕』上映&トークご案内"
    body = "主催：明治学院大学平和研究所、共催：当会"
    assert _resolve_organizer(title, body) == "明治学院大学平和研究所"


def test_ftip_third_party_event_without_signal_is_none():
    title = "東京国立博物館「フォルモサの豊かな暮らし」開催中"
    body = "当会でも以前紹介しました。"
    assert _resolve_organizer(title, body) is None


# --- Peatix -------------------------------------------------------------

def test_peatix_group_href_accepts_absolute_and_relative():
    assert _GROUP_HREF_RE.search("https://peatix.com/group/12345")
    assert _GROUP_HREF_RE.search("/group/12345/events")


def test_peatix_group_href_skips_nav_links():
    assert not _GROUP_HREF_RE.search("https://peatix.com/group/browse")
    assert not _GROUP_HREF_RE.search("/group/top")


def test_peatix_organizer_line_added_when_missing_from_body():
    assert format_organizer_line("台湾原住民族との交流会", "講演のご案内") == "主催者: 台湾原住民族との交流会\n\n"


def test_peatix_organizer_line_skipped_when_empty_or_present():
    assert format_organizer_line("", "本文") == ""
    assert format_organizer_line("ABC", "主催：ABC") == ""


# --- Annotator guard ----------------------------------------------------

def _event(**kw):
    base = {"id": "e1", "source_name": "peatix", "organizer": None}
    base.update(kw)
    return base


def test_guard_keeps_organizer_found_in_raw_text():
    assert _organizer_has_evidence("X会", "主催：X会", _event(), {})


def test_guard_keeps_scraper_organizer_not_in_raw_text():
    ev = _event(organizer="Peatixグループ名")
    assert _organizer_has_evidence("Peatixグループ名", "本文のみ", ev, {})


def test_guard_keeps_source_default_organizer():
    ev = _event(source_name="tcc")
    assert _organizer_has_evidence("台湾文化センター", "本文のみ", ev, {"tcc": {"organizer": "台湾文化センター"}})


def test_guard_keeps_human_corrected_organizer():
    assert _organizer_has_evidence("人手修正", "本文のみ", _event(), {}, {"organizer": "人手修正"})


def test_guard_discards_gpt_value_without_evidence():
    # 2026-05-06 incident: few-shot name leaked onto an unrelated event.
    ev = _event(organizer="別の主催者")
    assert not _organizer_has_evidence("セシリアママ", "本文のみ", ev, {})


# --- Peatix organizer card / subdomain links (2026-11 layout) ------------
# Observed 2026-11-29 on peatix.com/event/4959470, 4942573, 5054391: the organizer
# link is the organizer's subdomain, not /group/<id>.

def test_peatix_organizer_href_accepts_subdomain_channels():
    assert is_organizer_href("https://bigromanticent.peatix.com")
    assert is_organizer_href("https://ftip1993.peatix.com/")
    assert is_organizer_href("https://peatix.com/group/7189243")


def test_peatix_organizer_href_skips_peatix_own_hosts():
    assert not is_organizer_href("https://peatix.com/")
    assert not is_organizer_href("https://www.peatix.com")
    assert not is_organizer_href("https://us-help-organizer.peatix.com/support/tickets/new")
    assert not is_organizer_href("https://help.peatix.com")
    assert not is_organizer_href("https://peatix.com/group/browse")
    assert not is_organizer_href(None)


def test_peatix_clean_organizer_name():
    assert clean_organizer_name("  BIG ROMANTIC ENTERTAINMENT\n (大浪漫娛樂集團) ") == "BIG ROMANTIC ENTERTAINMENT (大浪漫娛樂集團)"
    assert clean_organizer_name("x" * 101) == ""
    assert clean_organizer_name(None) == ""


class _El:
    def __init__(self, text, href=None):
        self._text, self._href = text, href

    def inner_text(self):
        return self._text

    def get_attribute(self, name):
        return self._href if name == "href" else None


class _Page:
    """Minimal stand-in for a Playwright Page: selector -> element(s)."""

    def __init__(self, one=None, links=()):
        self._one, self._links = one or {}, list(links)

    def wait_for_function(self, *a, **kw):
        return None

    def query_selector(self, sel):
        return self._one.get(sel)

    def query_selector_all(self, sel):
        return self._links if sel == "a[href]" else []


def _extract(page):
    return extract_organizer_from_page(page)


def test_peatix_extract_prefers_organizer_card():
    page = _Page(
        one={".organizer-card__name-link": _El("誠品生活日本橋", "https://peatix.com/group/7189243")},
        links=[_El("ほか", "https://peatix.com/group/1")],
    )
    assert _extract(page) == "誠品生活日本橋"


def test_peatix_extract_falls_back_to_subdomain_link():
    page = _Page(links=[
        _El("主催を始める", "https://peatix.com/event/create"),
        _El("ヘルプ", "https://us-help-organizer.peatix.com/support/tickets/new"),
        _El("BUG", "https://bugart.peatix.com"),
    ])
    assert _extract(page) == "BUG"


def test_peatix_extract_ignores_follow_container_text():
    # .follow-organizer-container ("Stay informed") must not become the organizer.
    page = _Page(one={".follow-organizer-container": _El("Stay informed")})
    assert _extract(page) == ""

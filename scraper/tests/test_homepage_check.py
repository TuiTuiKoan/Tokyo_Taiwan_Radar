import urllib.error

import pytest

import homepage_check as hc

ID_A = "0c11a925-ff7d-41ec-959c-de87413853b3"
ID_B = "1c11a925-ff7d-41ec-959c-de87413853b3"
OK = {"ja": (5, "5 筆活動"), "zh": (5, "5 筆活動"), "en": (5, "5 筆活動")}
EMPTY = {**OK, "zh": (0, "0 筆活動")}


@pytest.fixture
def api(monkeypatch):
    """Fake GitHub; `issues` is what is open, `calls` the writes made."""
    state = {"issues": [], "calls": [], "line": []}

    def github(method, path, payload=None):
        if method == "GET":
            return state["issues"]
        state["calls"].append((method, path, payload))
        return {"number": 7, "html_url": "https://example.test/7"}

    monkeypatch.setattr(hc, "github", github)
    monkeypatch.setattr(hc, "send_line", state["line"].append)
    monkeypatch.setattr(hc.time, "sleep", lambda _: None)
    monkeypatch.setenv("GITHUB_REPOSITORY_OWNER", "owner")
    return state


def alert(login=hc.BOT_LOGIN):
    return {"number": 7, "user": {"login": login}, "body": hc.MARKER}


def test_counts_distinct_events_of_the_locale_only():
    html = f'/ja/events/{ID_A} "/ja/events/{ID_A}" /ja/events/{ID_B} /zh/events/{ID_A} /ja/events/x'
    assert hc.count_events(html, "ja") == 2
    assert hc.count_events("<p>条件に合うイベントがありません</p>", "ja") == 0


def test_empty_homepage_opens_one_assigned_issue(api):
    hc.report(EMPTY)
    [(method, path, payload)] = api["calls"]
    assert (method, path) == ("POST", "/issues")
    assert payload["assignees"] == ["owner"] and hc.MARKER in payload["body"]
    assert len(api["line"]) == 1


def test_ongoing_outage_is_silent(api):
    api["issues"] = [alert()]
    hc.report(EMPTY)
    assert api["calls"] == [] and api["line"] == []


def test_recovery_closes_the_issue(api):
    api["issues"] = [alert()]
    hc.report(OK)
    assert api["calls"][-1][:2] == ("PATCH", "/issues/7")
    assert api["calls"][-1][2]["state"] == "closed"
    assert len(api["line"]) == 1


def test_healthy_is_silent(api):
    hc.report(OK)
    assert api["calls"] == [] and api["line"] == []


def test_marker_posted_by_someone_else_is_ignored(api):
    api["issues"] = [alert(login="stranger")]
    hc.report(EMPTY)
    assert api["calls"][0][1] == "/issues"


def test_one_bad_response_is_retried(api, monkeypatch):
    pages = iter([urllib.error.URLError("boom"), "", f"/ja/events/{ID_A}"])

    def fetch(_):
        page = next(pages)
        if isinstance(page, Exception):
            raise page
        return page

    monkeypatch.setattr(hc, "fetch", fetch)
    assert hc.check_locale("ja")[0] == 1


def test_unreachable_page_is_reported(api, monkeypatch):
    def fetch(_):
        raise urllib.error.URLError("boom")

    monkeypatch.setattr(hc, "fetch", fetch)
    count, detail = hc.check_locale("ja")
    assert count is None and "boom" in detail


def test_line_failure_does_not_raise(monkeypatch):
    import line_notify

    def broken(_):
        raise RuntimeError("429")

    monkeypatch.setattr(line_notify, "send_line_message", broken)
    hc.send_line("x")

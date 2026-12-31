"""
Homepage check: tell the owner when a public homepage lists no events.

A monitor that only looks at the HTTP status misses this failure: when Supabase
refuses reads the homepage still answers 200 with an empty list (#799).

One outage gives one alert. The open GitHub issue is the state: it is created
when the problem starts, nothing more is sent while it stays open, and it is
closed when every homepage lists events again. The issue is assigned to the
owner, so GitHub notifies them even when the LINE monthly limit is used up
(#539). LINE is sent as well, best effort.

Not covered: the homepage data is cached and stays visible while Supabase is
down, so an outage shows up here only when there is no cached list to serve.

Usage:
    python homepage_check.py            # check, open/close the issue, send LINE
    python homepage_check.py --dry-run  # check and print only
"""

import argparse
import json
import logging
import os
import re
import sys
import time
import urllib.error
import urllib.request

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

SITE_URL = "https://tokyotaiwanradar.com"
LOCALES = ("ja", "zh", "en")
ATTEMPTS = 3
RETRY_SECONDS = 30
MARKER = "<!-- homepage-check:no-events -->"
BOT_LOGIN = "github-actions[bot]"
_UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"


def count_events(html: str, locale: str) -> int:
    """Number of distinct event pages the homepage links to."""
    return len(set(re.findall(rf"/{locale}/events/({_UUID})", html)))


def fetch(url: str) -> str:
    request = urllib.request.Request(
        url, headers={"User-Agent": "TokyoTaiwanRadar-HomepageCheck/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def check_locale(locale: str) -> tuple[int | None, str]:
    """Return (event count, detail). The count is None if the page never loaded."""
    count, detail = None, ""
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(RETRY_SECONDS)
        try:
            count = count_events(fetch(f"{SITE_URL}/{locale}"), locale)
            detail = f"{count} 筆活動"
            if count:
                break
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            count, detail = None, f"打不開（{exc}）"
    return count, detail


def github(method: str, path: str, payload: dict | None = None):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}{path}",
        method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def find_open_alert() -> int | None:
    # Only issues this workflow opened count: anyone can post the marker in a
    # public repository.
    issues = github("GET", "/issues?state=open&per_page=100&creator=github-actions%5Bbot%5D")
    for issue in issues:
        if issue["user"]["login"] == BOT_LOGIN and MARKER in (issue.get("body") or ""):
            return issue["number"]
    return None


def send_line(text: str) -> None:
    """Best effort: LINE must never stop or fail the GitHub alert."""
    try:
        from line_notify import send_line_message

        if not send_line_message(text):
            logger.warning("LINE alert not delivered; the GitHub issue is the alert")
    except Exception:
        logger.exception("LINE alert failed; the GitHub issue is the alert")


def report(results: dict[str, tuple[int | None, str]]) -> None:
    broken = [locale for locale, (count, _) in results.items() if not count]
    summary = "\n".join(
        f"- {SITE_URL}/{locale}：{detail}" for locale, (_, detail) in results.items()
    )
    alert = find_open_alert()

    if broken and alert is None:
        issue = github("POST", "/issues", {
            "title": "🚨 網站首頁沒有顯示活動",
            "assignees": [os.environ["GITHUB_REPOSITORY_OWNER"]],
            "body": (
                f"{MARKER}\n## 現象\n\n{summary}\n\n"
                f"每頁都已重試 {ATTEMPTS} 次。\n\n## 先看這裡\n\n"
                "1. Supabase 是否被限制（流量、帳單）："
                "https://supabase.com/dashboard/org/_/usage\n"
                "2. Vercel 最近一次部署是否失敗。\n\n"
                "首頁恢復後，這張 issue 會自動關閉。"
            ),
        })
        logger.info("Opened alert issue #%s", issue["number"])
        send_line(f"🚨 網站首頁沒有顯示活動\n{summary}\n{issue['html_url']}")
    elif broken:
        logger.info("Still broken; alert issue #%s is already open", alert)
    elif alert is not None:
        github("POST", f"/issues/{alert}/comments", {"body": f"✅ 首頁已恢復。\n\n{summary}"})
        github("PATCH", f"/issues/{alert}", {"state": "closed", "state_reason": "completed"})
        logger.info("Recovered; closed alert issue #%s", alert)
        send_line(f"✅ 網站首頁已恢復\n{summary}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Alert when a homepage lists no events")
    parser.add_argument("--dry-run", action="store_true", help="Check and print only")
    args = parser.parse_args()

    results = {locale: check_locale(locale) for locale in LOCALES}
    for locale, (_, detail) in results.items():
        logger.info("%s: %s", locale, detail)

    if args.dry_run:
        return 0 if all(count for count, _ in results.values()) else 1
    report(results)
    return 0


if __name__ == "__main__":
    sys.exit(main())

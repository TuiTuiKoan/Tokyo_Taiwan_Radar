"""
_oneoff_cleanup_overlong_venue_fields.py — clean venue fields that hold a whole
paragraph instead of a place (#773, Phase 2).

Before #774 the annotator read 会場：/場所： to the line end, so some events
store hundreds or thousands of chars of programme text as location_name.
For every venue/address field over its limit (100 chars; 200 for *_en) this script:

  - location_name     → re-extracted from raw_description with the fixed
                        _extract_venue_from_raw; NULL if nothing short is found
                        or the event is a pure publication (no venue by policy)
  - location_address  → re-extracted address, else NULL
  - *_zh / *_en       → NULL (the web falls back to the Japanese field)

Fields locked in field_corrections are never touched; they are listed so a
human can decide. Only overlong fields change; short fields stay as they are.

Usage:
    python _oneoff_cleanup_overlong_venue_fields.py            # dry run (default)
    python _oneoff_cleanup_overlong_venue_fields.py --apply    # write

--apply updates each event only if its updated_at is unchanged since the read
(compare-and-set), so a concurrent edit is skipped, not overwritten. Venue
values are never put into a filter: a 3,000-char value in the URL is what
broke enrich_addresses in #761.
"""

from __future__ import annotations

import argparse
import os

from annotator import _extract_venue_from_raw, venue_field_limit
from db_paging import fetch_all
from publication_rules import is_pure_publication_record

VENUE_FIELDS = (
    "location_name",
    "location_name_zh",
    "location_name_en",
    "location_address",
    "location_address_zh",
    "location_address_en",
)
IN_BATCH = 50


def overlong_fields(row: dict) -> list[str]:
    return [f for f in VENUE_FIELDS if len(row.get(f) or "") > venue_field_limit(f)]


def plan_event(row: dict, raw_description: str, locked: set[str]) -> tuple[dict, list[str]]:
    """Return (changes, skipped_locked_fields) for one event."""
    changes: dict = {}
    skipped: list[str] = []
    fields = overlong_fields(row)
    if not fields:
        return changes, skipped
    extracted = _extract_venue_from_raw(raw_description or "")
    pure_pub = is_pure_publication_record(row)
    for field in fields:
        if field in locked:
            skipped.append(field)
            continue
        if field == "location_name":
            changes[field] = None if pure_pub else extracted.get("location_name")
        elif field == "location_address":
            changes[field] = None if pure_pub else extracted.get("location_address")
        else:
            changes[field] = None
    return changes, skipped


def _event_url(event_id: str) -> str:
    return f"https://tokyotaiwanradar.com/ja/events/{event_id}"


def _short(value: str | None, n: int = 50) -> str:
    if value is None:
        return "NULL"
    return value if len(value) <= n else f"{value[:n]}…({len(value)} chars)"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    args = parser.parse_args()

    from dotenv import load_dotenv
    from supabase import create_client

    load_dotenv()
    sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])

    cols = "id, source_name, is_active, event_form, updated_at, " + ", ".join(VENUE_FIELDS)
    rows = [r for r in fetch_all(lambda: sb.table("events").select(cols).order("id")) if overlong_fields(r)]
    ids = [r["id"] for r in rows]

    raw_by_id: dict[str, str] = {}
    locks: dict[str, set[str]] = {}
    for i in range(0, len(ids), IN_BATCH):
        batch = ids[i:i + IN_BATCH]
        for r in sb.table("events").select("id, raw_description").in_("id", batch).execute().data or []:
            raw_by_id[r["id"]] = r.get("raw_description") or ""
        for r in (
            sb.table("field_corrections").select("event_id, field_name")
            .in_("event_id", batch).in_("field_name", list(VENUE_FIELDS)).execute().data or []
        ):
            locks.setdefault(r["event_id"], set()).add(r["field_name"])

    print(f"Events with an overlong venue field: {len(rows)} (dry_run={not args.apply})\n")
    changed = skipped_total = written = conflicts = 0
    for row in sorted(rows, key=lambda r: (not r.get("is_active"), r["source_name"], r["id"])):
        changes, skipped = plan_event(row, raw_by_id.get(row["id"], ""), locks.get(row["id"], set()))
        state = "active" if row.get("is_active") else "inactive"
        print(f"{_event_url(row['id'])}  [{row['source_name']}, {state}]")
        for field, new in changes.items():
            print(f"    {field}: {_short(row.get(field))}  →  {_short(new)}")
        for field in skipped:
            print(f"    {field}: LOCKED in field_corrections, left as is ({len(row.get(field) or '')} chars)")
        skipped_total += len(skipped)
        if not changes:
            continue
        changed += 1
        if args.apply:
            res = (
                sb.table("events").update(changes)
                .eq("id", row["id"]).eq("updated_at", row["updated_at"])
                .execute()
            )
            if res.data:
                written += 1
            else:
                conflicts += 1
                print("    !! skipped: the event changed since it was read")

    print(f"\nevents to change={changed} locked_fields_skipped={skipped_total}", end="")
    print(f" written={written} conflicts={conflicts}" if args.apply else " (dry run, nothing written)")


if __name__ == "__main__":
    main()

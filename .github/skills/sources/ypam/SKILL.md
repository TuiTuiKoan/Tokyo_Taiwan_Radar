---
name: ypam
description: "Platform rules, edition discovery, Taiwan country-tag filter, and weekday-based year resolution for the YPAM (横浜国際舞台芸術ミーティング) scraper"
applyTo: scraper/sources/ypam.py
---

# ypam — Platform Skill

## Platform Profile

| Property | Value |
|----------|-------|
| Source name | `ypam` |
| URL | `https://ypam.jp/{edition}/program/index.html` |
| Rendering | Static HTML |
| Coverage | 神奈川県横浜市（年1回。2027 年版は 2/5〜2/14、2025 年版以前は 11 月末〜12 月） |
| Events/year | 約 5 件（2027 年版：85 プログラム中、台湾タグ 5 件） |
| Cadence | weekly（`WEEKLY_SOURCES`） |

## Key Characteristics

- Each edition has its own year directory (`/2027/`). The scraper tries next year, then this year.
- `?q12=台湾` is a server-side country filter on the listing (verified 2026-12-05: 5 programmes).
- Programme pages are `/{edition}/program/{code}/index.html`; the code prefix follows the programme type (`sc05` = Showcase).
- Dates are printed without a year (`2.12 Fri 19:00`). The weekday decides between `edition-1` and `edition`.
- The site header prints the edition period (`YPAM2027: 2.5 Fri – 2.14 Sun`); it is removed before date extraction.
- Off-season the listing is missing or every programme is older than the 30-day lookback: 0 events is expected.

## Field Mappings

| Event field | Source |
|------------|--------|
| `source_id` | `ypam_{edition}_{code}` |
| `raw_title` / `name_ja` | `{type label}{edition}：{og:title without the site suffix}` |
| `raw_description` | `開催日時:` line + edition line + main text (max 6,000 chars) |
| `start_date` / `end_date` | earliest / latest `M.D Www` in the main text |
| `location_prefectures` | `["神奈川県"]` |
| `category` | `["performing_arts"]` |
| venue, address, price, performers | left to the annotator |

## Troubleshooting

- `listing … has no programme codes (markup changed?)`: the listing no longer contains `program/{code}` paths. Check how programme cards link to their pages.
- `programme … skipped (title=…, start_date=None)`: the date format changed; update `_DATE_RE`.

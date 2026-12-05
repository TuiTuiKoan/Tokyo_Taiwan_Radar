-- ============================================================
-- 111: register ypam (横浜国際舞台芸術ミーティング) in sources registry
-- ------------------------------------------------------------
-- Follows scraper/sources/ypam.py. Weekly, organizer.
-- Non-breaking: registry rows only affect the admin /sources report; scraping is
-- driven by SCRAPERS in main.py, not by this table.
-- Run via Supabase Dashboard -> SQL Editor.
-- ============================================================

INSERT INTO sources (id, name, type, frequency, official_url, sort_order) VALUES
  ('ypam','YPAM 横浜国際舞台芸術ミーティング','organizer','weekly','https://ypam.jp/', 360)
ON CONFLICT (id) DO UPDATE SET
  name         = EXCLUDED.name,
  type         = EXCLUDED.type,
  frequency    = EXCLUDED.frequency,
  official_url = EXCLUDED.official_url,
  sort_order   = EXCLUDED.sort_order,
  updated_at   = NOW();

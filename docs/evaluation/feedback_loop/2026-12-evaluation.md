# 閉環效能指標 — 2026-12
_Generated: 2026-12-02 00:02 JST_

## A1 — 重犯率（Recurrence Rate）
過去 90 天中，同一 source × field_name 被修正 ≥ 2 次的組合數：**2**
只計人工修正（`corrected_by` 有值）；腳本寫入 3539 筆不計入，那是 annotator 鎖定、qa_auto_fix 與出版政策的正常運作（#373）。

| source_name | field_name | count |
|---|---|---|
| user_submission | organizer_type | 2 |
| user_submission | description_ja | 2 |

## A2 — 每筆受保護欄位數（Protected Fields per Event）
field_protect_hits 以欄位計數，一筆事件可貢獻多次，因此這是每筆平均值，不是百分比。

| 期間 | 受保護欄位次 | Annotated Events | 每筆平均 |
|---|---|---|---|
| 30d | 5992 | 1287 | 4.66 |
| 60d | 12026 | 2546 | 4.72 |
| 90d | 15181 | 3235 | 4.69 |

## A3 — 首次正確率（First-Pass Accuracy）
過去 30 天新事件中，24h 內被讀者從前台報錯的比例（per source）。
只計前台回報（locale 非空）；只排名新事件 ≥ 5 筆的來源。同期 24h 內：讀者回報 0 筆事件，系統自動回報 159 筆事件（不計入）。

| source_name | 新事件數 | 24h 內報錯 | 錯誤率 |
|---|---|---|---|
| ks_cinema | 83 | 0 | 0.0% |
| ndl_opensearch | 70 | 0 | 0.0% |
| google_news_rss | 34 | 0 | 0.0% |
| gguide_tv | 27 | 0 | 0.0% |
| prtimes | 23 | 0 | 0.0% |
| note_creators | 22 | 0 | 0.0% |
| iwafu | 13 | 0 | 0.0% |
| tokyoartbeat | 13 | 0 | 0.0% |
| asahiculture | 11 | 0 | 0.0% |
| kokuchpro | 6 | 0 | 0.0% |

## A4 — 修復延遲（Repair Latency）
過去 180 天 field_corrections.created_at − events.created_at 中位數（per source）：
只計人工修正（`corrected_by` 有值）；腳本寫入 10651 筆不計入，那是 annotator 鎖定、qa_auto_fix 與出版政策的正常運作（#373）。

| source_name | 修正次數 | 中位數（天） |
|---|---|---|
| peatix | 1 | 108.7 |
| user_submission | 24 | 0.0 |

## 其他健檢指標（摘要）
- field_protect_hits (30d): 5992
- field_corrections (30d): 1184
- category_corrections (30d): 0
- selection_reason_corrections (30d): 0

## Researcher 健康度（30d）
過去 30 天 `research_sources` 各 status 計數（retrospective）：

| status | count |
|---|---|
| implemented | 1 |
| not-viable | 0 |
| candidate | 0 |
| researched | 0 |
| other | 0 |
| **total** | **1** |

通過率：**100.0%** （implemented / (implemented + not-viable)）

_v6 降級版：先觀察 30–60 天 baseline 再考慮 LINE 警報門檻。_

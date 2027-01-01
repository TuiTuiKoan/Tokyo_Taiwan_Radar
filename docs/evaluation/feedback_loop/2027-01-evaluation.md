# 閉環效能指標 — 2027-01
_Generated: 2027-01-01 14:55 JST_

## A1 — 重犯率（Recurrence Rate）
過去 90 天中，同一 source × field_name 被修正 ≥ 2 次的組合數：**2**
只計人工修正（`corrected_by` 有值）；腳本寫入 3495 筆不計入，那是 annotator 鎖定、qa_auto_fix 與出版政策的正常運作（#373）。

| source_name | field_name | count |
|---|---|---|
| user_submission | organizer_type | 2 |
| user_submission | description_ja | 2 |

## A2 — 每筆受保護欄位數（Protected Fields per Event）
field_protect_hits 以欄位計數，一筆事件可貢獻多次，因此這是每筆平均值，不是百分比。

| 期間 | 受保護欄位次 | Annotated Events | 每筆平均 |
|---|---|---|---|
| 30d | 4642 | 1038 | 4.47 |
| 60d | 10586 | 2324 | 4.56 |
| 90d | 16835 | 3621 | 4.65 |

## A3 — 首次正確率（First-Pass Accuracy）
過去 30 天新事件中，24h 內被讀者從前台報錯的比例（per source）。
只計前台回報（locale 非空）；只排名新事件 ≥ 5 筆的來源。同期 24h 內：讀者回報 0 筆事件，系統自動回報 86 筆事件（不計入）。

| source_name | 新事件數 | 24h 內報錯 | 錯誤率 |
|---|---|---|---|
| gguide_tv | 51 | 0 | 0.0% |
| ndl_opensearch | 30 | 0 | 0.0% |
| prtimes | 25 | 0 | 0.0% |
| google_news_rss | 22 | 0 | 0.0% |
| note_creators | 19 | 0 | 0.0% |
| rti_jp | 14 | 0 | 0.0% |
| kokuchpro | 9 | 0 | 0.0% |
| iwafu | 7 | 0 | 0.0% |

## A4 — 修復延遲（Repair Latency）
過去 180 天 field_corrections.created_at − events.created_at 中位數（per source）：
只計人工修正（`corrected_by` 有值）；腳本寫入 8264 筆不計入，那是 annotator 鎖定、qa_auto_fix 與出版政策的正常運作（#373）。

| source_name | 修正次數 | 中位數（天） |
|---|---|---|
| peatix | 1 | 108.7 |
| user_submission | 18 | 0.0 |

## 其他健檢指標（摘要）
- field_protect_hits (30d): 4642
- field_corrections (30d): 593
- category_corrections (30d): 0
- selection_reason_corrections (30d): 0

## Researcher 健康度（30d）
過去 30 天 `research_sources` 各 status 計數（retrospective）：

| status | count |
|---|---|
| implemented | 0 |
| not-viable | 0 |
| candidate | 0 |
| researched | 0 |
| other | 0 |
| **total** | **0** |

通過率：**n/a** （implemented / (implemented + not-viable)）

_v6 降級版：先觀察 30–60 天 baseline 再考慮 LINE 警報門檻。_

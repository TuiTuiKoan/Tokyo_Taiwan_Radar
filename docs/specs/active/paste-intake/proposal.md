---
slug: paste-intake
title: 貼上活動訊息自動填寫（Paste intake）
status: active
branch: feat/paste-intake
created: 2026-12-04
tags: [web, intake, llm]
---

## What（做什麼）

建立活動精靈新增第三種方式「貼上活動訊息，AI 自動填寫」，並把最後一步改成三語並列對照。

```
步驟 1 貼上   整段貼上公告文字 ＋ 選活動語言（依文字自動判斷，可改）
              → POST /api/{account,admin}/extract-from-text → 表單欄位
步驟 2 補充   只顯示所選語言的名稱與說明；主辦者補空白的必填欄位
              → 既有的「儲存並自動翻譯補全」（annotate-event）
步驟 3 確認   名稱、說明三語並列（原文在前，標示「原文／AI 翻譯」）→ 公開發佈
```

三語並列對照套用在三種方式（手動、圖片、貼上）的最後一步。

## Why（為什麼）

- 主辦者手上通常已有一段公告文字（新聞稿、通知信）。逐格手動輸入費時，也很少有人會自己補三語。
- 人名、團體名、場地名是 AI 翻譯最容易出錯的地方，三語上下分開排列時不容易比對。

## Non-Goals（不做什麼）

- 不抓取貼上文字裡的網址內容（那是 `url-intake` 的範圍）。
- 不新增資料表或 migration：額度共用既有的 `extract` 計數（每人每天 10 次、全站 100 次）。
- 不改 annotate-event 的翻譯提示詞。
- 不把主辦、出演者、場地等單一語言欄位改成三語欄位。

## Design（設計）

- `web/lib/intakeTextExtract.ts`：提示詞與輸出檢查的單一來源，兩條 route 共用。
  - 模型 `gpt-4o-mini`，`temperature: 0`，JSON 輸出；貼上文字包在 `<announcement>` 內並聲明為資料。
  - 只以所選語言填寫，回傳的 `name`／`description` 對應到 `name_<lang>`／`description_<lang>`；其他語言的名稱與說明一律丟棄，交給 annotate 翻譯。
  - 公告沒有說明段落時，以公告內的事實寫 1 到 3 句說明，不加入公告以外的內容。
  - 網址必須是貼上文字中完整出現的網址，否則丟棄；日期必須是實際存在的 `YYYY-MM-DD`；分類與活動形式只留合法值。
  - 文字長度 20 到 6,000 字，在扣額度之前檢查。
- `EventIntakeWizard`：新增 `text` 模式（3 步）。選擇頁把貼上放在第一個。貼上模式的主要語言欄位視為主辦者確認過的原文，翻譯時鎖定（與手動模式相同）。
- `AdminEventForm`：新增 `compareTranslations`，桌面三欄並列，手機依語言上下排列。

## 驗證

- `pnpm run test:paste-intake`（已加入 `prebuild`）。
- 尚未以真實模型呼叫驗證欄位填寫率，見 tasks M2。

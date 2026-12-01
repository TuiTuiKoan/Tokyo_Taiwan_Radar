# 歷史事件回測 — 2026-12-02

- 樣本：100 筆（母體 2185 筆：有效、母事件、建立超過 30 天），依來源分層，seed 202612
- 比較欄位：name_zh, name_en, description_zh, description_en, category, event_form；電影片名屬於查詢型評估，不比較
- 花費：$0.2963（估計）
- 略過（raw 文字為空或 LLM 錯誤）：0

## 總覽

| 欄位 | 一致 | 保護命中 | 沉默漂移 | GPT 倒退 |
|---|---|---|---|---|
| category | 28 | 6 | 60 | 3 |
| description_en | 71 | 8 | 18 | 0 |
| description_zh | 70 | 10 | 17 | 0 |
| event_form | 65 | 1 | 8 | 0 |
| name_en | 59 | 7 | 14 | 0 |
| name_zh | 62 | 5 | 13 | 0 |
| **合計** | **355** | **37** | **130** | **3** |

- **保護命中**：LLM 現在會給出不同答案，但 `field_corrections` 鎖住了既有值，保護機制正常。
- **沉默漂移**：值不同、沒有鎖、兩邊都有值。可能是舊資料錯了，也可能是 prompt 改變了判斷；列入下方人工檢查清單。
- **GPT 倒退**：新輸出變空，或 category 退回 `senses`。需要對照 annotator 的 git 歷史找原因。

## GPT 倒退（3）

| 事件 | source | 欄位 | 目前值 | 重跑結果 | 分數 |
|---|---|---|---|---|---|
| [8c2320f1](https://tokyotaiwanradar.com/ja/events/8c2320f1-4f3f-490b-8fee-843955354a89) | go_taiwan | category | ["performing_arts"] | [] | — |
| [e48c1866](https://tokyotaiwanradar.com/ja/events/e48c1866-9ff2-479b-88ad-04d396e5b95f) | google_news_rss | category | ["senses"] | [] | — |
| [2cbe1f00](https://tokyotaiwanradar.com/ja/events/2cbe1f00-7560-426e-8c26-e0bf9be62feb) | ndl_opensearch | category | ["senses", "report"] | [] | — |

## 沉默漂移：人工檢查清單（130）

| 事件 | source | 欄位 | 目前值 | 重跑結果 | 分數 |
|---|---|---|---|---|---|
| [53502b72](https://tokyotaiwanradar.com/ja/events/53502b72-7c5f-4473-b546-ef04d7d496e6) | artistcafe | category | ["art", "exhibition", "lecture"] | ["exhibition"] | — |
| [ad098e66](https://tokyotaiwanradar.com/ja/events/ad098e66-a3b1-4e30-bb04-c82ee89c6015) | eslite_spectrum | category | ["lifestyle_food", "senses"] | ["lifestyle_food", "tea_alcohol"] | — |
| [a764bbe6](https://tokyotaiwanradar.com/ja/events/a764bbe6-89c4-4976-bec4-0818119d2720) | eslite_spectrum | category | ["workshop", "history"] | ["workshop"] | — |
| [b3ee3ec8](https://tokyotaiwanradar.com/ja/events/b3ee3ec8-c9d5-41f4-bee8-f0615747587b) | ftip | category | ["exhibition", "indigenous", "lecture"] | ["exhibition", "art", "indigenous"] | — |
| [e73bb619](https://tokyotaiwanradar.com/ja/events/e73bb619-8cfc-4b81-a185-373bceec957b) | gguide_tv | category | ["tv_program", "geopolitics"] | ["tv_program"] | — |
| [cf518500](https://tokyotaiwanradar.com/ja/events/cf518500-fd0f-4942-be43-77a99e2b6cc1) | gguide_tv | category | ["tv_program", "drama", "report"] | ["tv_program", "drama"] | — |
| [689cfc87](https://tokyotaiwanradar.com/ja/events/689cfc87-acff-4cdf-bafa-6012ef69ee14) | gguide_tv | category | ["tv_program", "geopolitics", "history"] | ["tv_program", "geopolitics"] | — |
| [56a8c837](https://tokyotaiwanradar.com/ja/events/56a8c837-cd95-4d22-812e-1101a6bb912e) | gguide_tv | category | ["tv_program", "geopolitics"] | ["tv_program"] | — |
| [1cfbe871](https://tokyotaiwanradar.com/ja/events/1cfbe871-c881-4561-8e45-e817d87cab65) | google_news_rss | category | ["business", "taiwan_japan", "lecture"] | ["business"] | — |
| [dbda1a09](https://tokyotaiwanradar.com/ja/events/dbda1a09-6ac9-44ac-9cec-cc46fb231f79) | google_news_rss | category | ["senses", "lecture"] | ["geopolitics"] | — |
| [00bf807e](https://tokyotaiwanradar.com/ja/events/00bf807e-610e-4264-b4c5-6f8e8dfb9825) | google_news_rss | category | ["movie", "lecture", "geopolitics", "history"] | ["movie", "lecture"] | — |
| [c017a7c8](https://tokyotaiwanradar.com/ja/events/c017a7c8-47ea-482b-a1c8-2b44fe7122bf) | google_news_rss | category | ["movie", "documentary", "geopolitics"] | ["documentary"] | — |
| [eadd35c3](https://tokyotaiwanradar.com/ja/events/eadd35c3-cf78-49dd-9f9c-a36f447a13ac) | hakusuisha | category | ["books_media"] | ["lecture"] | — |
| [e335519e](https://tokyotaiwanradar.com/ja/events/e335519e-8b26-4906-bc06-1942163ee77a) | hanmoto | category | ["senses"] | ["books_media", "tourism"] | — |
| [b1762c14](https://tokyotaiwanradar.com/ja/events/b1762c14-8e58-48fb-a4dc-8f2b0a12e0f0) | hanmoto | category | ["books_media", "history", "lecture", "geopolitics"] | ["books_media", "history"] | — |
| [e7d9ef5d](https://tokyotaiwanradar.com/ja/events/e7d9ef5d-248f-43c3-8f34-999c39a473e8) | iwafu | category | ["senses", "design_craft"] | ["exhibition", "workshop"] | — |
| [896eac1c](https://tokyotaiwanradar.com/ja/events/896eac1c-55bc-4c31-91ba-a01d442be3c5) | iwafu | category | ["senses"] | ["competition"] | — |
| [91f643fd](https://tokyotaiwanradar.com/ja/events/91f643fd-a214-4c18-adf5-42bf3c8b798e) | iwafu | category | ["senses"] | ["exhibition"] | — |
| [9d9f332c](https://tokyotaiwanradar.com/ja/events/9d9f332c-2fcd-489f-b1b8-68bb01e980cf) | iwafu | category | ["lifestyle_food"] | ["lifestyle_food", "market"] | — |
| [ea66c2b6](https://tokyotaiwanradar.com/ja/events/ea66c2b6-87fb-4fb9-8d48-d7dd695ea272) | jats | category | ["academic", "history", "lecture", "report"] | ["lecture", "history", "indigenous"] | — |
| [5e8bdeff](https://tokyotaiwanradar.com/ja/events/5e8bdeff-f3df-4c86-90af-975792992d38) | kokuchpro | category | ["study_abroad", "tourism"] | ["study_abroad", "lifestyle_food"] | — |
| [44be5d9b](https://tokyotaiwanradar.com/ja/events/44be5d9b-1e6a-4006-800d-f2610eecbddd) | koryu | category | ["art", "exhibition"] | ["exhibition"] | — |
| [8d8484a8](https://tokyotaiwanradar.com/ja/events/8d8484a8-1ce2-4673-bbcc-fa675c166147) | ks_cinema | category | ["senses"] | ["movie"] | — |
| [08553a0d](https://tokyotaiwanradar.com/ja/events/08553a0d-09e8-4a67-94ff-d06372f73411) | ks_cinema | category | ["movie"] | ["movie", "documentary"] | — |
| [a70d726d](https://tokyotaiwanradar.com/ja/events/a70d726d-a40e-4ca7-b7f4-b7e0273e2722) | ks_cinema | category | ["movie", "documentary"] | ["movie"] | — |
| [3995e531](https://tokyotaiwanradar.com/ja/events/3995e531-4ebe-403a-ac4d-f1bc7119c5c9) | ndl_opensearch | category | ["books_media"] | ["books_media", "tourism"] | — |
| [10fcb5ab](https://tokyotaiwanradar.com/ja/events/10fcb5ab-90a1-4cbf-a03a-398bee20fabd) | ndl_opensearch | category | ["business", "geopolitics"] | ["academic"] | — |
| [3f62e533](https://tokyotaiwanradar.com/ja/events/3f62e533-e72d-4556-b63f-46ce3ea89085) | ndl_opensearch | category | ["books_media"] | ["books_media", "history"] | — |
| [a07b5224](https://tokyotaiwanradar.com/ja/events/a07b5224-a483-4dbd-a919-c9388aad1060) | ndl_opensearch | category | ["geopolitics"] | ["geopolitics", "academic"] | — |
| [4cfc7f8b](https://tokyotaiwanradar.com/ja/events/4cfc7f8b-4f31-4212-9ba0-7296b864688c) | ndl_opensearch | category | ["lecture", "geopolitics", "history"] | ["lecture", "history"] | — |
| [9e5b50ec](https://tokyotaiwanradar.com/ja/events/9e5b50ec-6cb0-4a52-bbd4-eadecb613cd1) | ndl_opensearch | category | ["books_media"] | ["history", "books_media"] | — |
| [067c1bfa](https://tokyotaiwanradar.com/ja/events/067c1bfa-86b8-4b28-9150-f367dd617afb) | ndl_opensearch | category | ["academic", "report"] | ["academic"] | — |
| [07d9cee7](https://tokyotaiwanradar.com/ja/events/07d9cee7-e333-4e87-ab56-ecccfcca9035) | ndl_opensearch | category | ["books_media"] | ["books_media", "history"] | — |
| [da286595](https://tokyotaiwanradar.com/ja/events/da286595-bb5d-4de5-b395-81c9d258b4ba) | ndl_opensearch | category | ["books_media", "lecture", "history", "report"] | ["books_media", "indigenous"] | — |
| [fe61ddf5](https://tokyotaiwanradar.com/ja/events/fe61ddf5-93af-4365-a005-61029a8291b8) | ndl_opensearch | category | ["academic", "geopolitics"] | ["academic"] | — |
| [885b2436](https://tokyotaiwanradar.com/ja/events/885b2436-6c39-480c-99aa-d2fe97ca2b92) | ndl_opensearch | category | ["books_media"] | ["books_media", "history"] | — |
| [738fdb62](https://tokyotaiwanradar.com/ja/events/738fdb62-e5c6-441c-bc4d-b1f80234464e) | ndl_opensearch | category | ["senses"] | ["geopolitics", "history"] | — |
| [5cc0d8dc](https://tokyotaiwanradar.com/ja/events/5cc0d8dc-0898-454e-951f-1f248c725231) | ndl_opensearch | category | ["academic"] | ["geopolitics", "academic"] | — |
| [8bbaec7f](https://tokyotaiwanradar.com/ja/events/8bbaec7f-a0ed-4b30-93be-694e5e998495) | ndl_opensearch | category | ["geopolitics", "taiwan_japan", "lecture", "history"] | ["geopolitics", "academic"] | — |
| [6f3b51d4](https://tokyotaiwanradar.com/ja/events/6f3b51d4-3f4b-410c-a32c-5be7c71c512c) | ndl_opensearch | category | ["lecture", "history", "taiwan_japan"] | ["lecture", "history"] | — |
| [de815987](https://tokyotaiwanradar.com/ja/events/de815987-aa05-4929-bc64-41991773bf0f) | ndl_opensearch | category | ["academic"] | ["academic", "geopolitics"] | — |
| [b91b7c4d](https://tokyotaiwanradar.com/ja/events/b91b7c4d-11d8-4d27-8102-f298cd1e085b) | ndl_opensearch | category | ["history", "art"] | ["art", "books_media"] | — |
| [42b78777](https://tokyotaiwanradar.com/ja/events/42b78777-81d0-4557-a192-be6334baa84e) | ndl_opensearch | category | ["art"] | ["books_media", "art"] | — |
| [399a6b58](https://tokyotaiwanradar.com/ja/events/399a6b58-7105-4fd0-b246-28eb2a61384e) | ndl_opensearch | category | ["books_media"] | ["books_media", "tourism"] | — |
| [d9cbfcec](https://tokyotaiwanradar.com/ja/events/d9cbfcec-3d3a-4b21-9eac-2781b519e573) | ndl_opensearch | category | ["academic", "report"] | ["academic"] | — |
| [eabc0843](https://tokyotaiwanradar.com/ja/events/eabc0843-45b5-45d5-b94b-9af22f637606) | note_creators | category | ["study_abroad", "taiwan_mandarin", "lecture"] | ["study_abroad", "taiwan_mandarin"] | — |
| [796a10c3](https://tokyotaiwanradar.com/ja/events/796a10c3-193f-4e8a-b2c7-5f1b88a549cf) | note_creators | category | ["movie", "history"] | ["movie"] | — |
| [4f1aaa9d](https://tokyotaiwanradar.com/ja/events/4f1aaa9d-b7cc-4b67-89c5-50e4f6cfaf24) | note_creators | category | ["taiwan_mandarin", "study_abroad"] | ["taiwan_mandarin", "study_abroad", "workshop"] | — |
| [35b66a6b](https://tokyotaiwanradar.com/ja/events/35b66a6b-88fd-4b8e-8889-b6fea3d501a3) | note_creators | category | ["movie", "history", "geopolitics"] | ["movie", "lecture"] | — |
| [98e25591](https://tokyotaiwanradar.com/ja/events/98e25591-f6d9-45c3-bbaf-1a6a7ea7e42f) | peatix | category | ["lifestyle_food", "lecture"] | ["lifestyle_food"] | — |
| [4e4c0ba6](https://tokyotaiwanradar.com/ja/events/4e4c0ba6-c0ec-4f24-9bb2-1fb165d6655a) | prtimes | category | ["lifestyle_food"] | ["market"] | — |
| [b78b7bbe](https://tokyotaiwanradar.com/ja/events/b78b7bbe-eb5d-4183-97e7-54cf79f88b26) | prtimes | category | ["lifestyle_food", "taiwan_japan"] | ["lifestyle_food", "market"] | — |
| [529c185a](https://tokyotaiwanradar.com/ja/events/529c185a-a02a-41db-87fc-98a78b240a34) | prtimes | category | ["lifestyle_food"] | ["lifestyle_food", "market"] | — |
| [05e20fe6](https://tokyotaiwanradar.com/ja/events/05e20fe6-922d-4895-b3f7-321e5c29b116) | prtimes | category | ["tourism", "lifestyle_food", "folklore"] | ["lifestyle_food", "tourism"] | — |
| [1077703b](https://tokyotaiwanradar.com/ja/events/1077703b-60e8-44f3-a4e6-91ff0101464e) | taiwan_cultural_center | category | ["books_media", "lecture", "history"] | ["lecture"] | — |
| [4c2ff205](https://tokyotaiwanradar.com/ja/events/4c2ff205-9465-4e29-b317-7a94d393bd99) | taiwan_cultural_center | category | ["movie", "documentary", "lecture", "history", "report"] | ["movie", "lecture"] | — |
| [33a06ff7](https://tokyotaiwanradar.com/ja/events/33a06ff7-8166-4411-b653-a5b0058f865e) | taiwan_festa | category | ["lifestyle_food", "market"] | ["lifestyle_food"] | — |
| [dfb490c8](https://tokyotaiwanradar.com/ja/events/dfb490c8-a520-43dd-a8c0-ec9dff38d7f1) | taiwanshi | category | ["academic", "lecture", "history"] | ["academic", "lecture"] | — |
| [60ee4ae6](https://tokyotaiwanradar.com/ja/events/60ee4ae6-b7d0-4195-bda0-1d2495a6cab0) | tokyoartbeat | category | ["senses"] | ["exhibition"] | — |
| [0636f613](https://tokyotaiwanradar.com/ja/events/0636f613-6fca-4165-b10b-48e6bf229017) | tsutaya_portal | category | ["senses", "design_craft"] | ["design_craft", "retail"] | — |
| [b1762c14](https://tokyotaiwanradar.com/ja/events/b1762c14-8e58-48fb-a4dc-8f2b0a12e0f0) | hanmoto | description_en | 【内容紹介】 紹介 台湾民主化運動の源流にもあたる、百年前の「台湾が最も輝いていた時代」（著者）を活写する、巨匠による… | This book is a historical novel depicting the roots of the … | 0.53 |
| [3995e531](https://tokyotaiwanradar.com/ja/events/3995e531-4ebe-403a-ac4d-f1bc7119c5c9) | ndl_opensearch | description_en | 図書 暮らしや文化を知ればもっと好きになる！ 台湾の教科書 図書を表すアイコン 暮らしや文化を知ればもっと好きになる！… | This book explores the charm of Taiwan from various angles,… | 0.53 |
| [a07b5224](https://tokyotaiwanradar.com/ja/events/a07b5224-a483-4dbd-a919-c9388aad1060) | ndl_opensearch | description_en | 著者: 門間 理良  <p><p><ul><li>タイトル：米中首脳会談で取り上げられた台湾</li><li>タイトル… | This book explores the topics related to Taiwan discussed i… | 0.44 |
| [067c1bfa](https://tokyotaiwanradar.com/ja/events/067c1bfa-86b8-4b28-9150-f367dd617afb) | ndl_opensearch | description_en | 図書 台湾現代住宅における環境的・社会的取り組み : 調査研究報告書 図書を表すアイコン 台湾現代住宅における環境的・… | This report summarizes research on environmental and social… | 0.46 |
| [4693fcc6](https://tokyotaiwanradar.com/ja/events/4693fcc6-5256-46f0-82f6-f412d78e8e4b) | ndl_opensearch | description_en | 記事 pdfを表すアイコン デジタルデータあり（HERMES-IR（一橋大学機関リポジトリ）） すぐに読む 学術機関リ… | This study explores the collaborative approach of the rehab… | 0.43 |
| [07d9cee7](https://tokyotaiwanradar.com/ja/events/07d9cee7-e333-4e87-ab56-ecccfcca9035) | ndl_opensearch | description_en | 図書 台湾からの亡命者王育徳の矜持 : 一生を祖国の夜明けに捧ぐ 図書を表すアイコン 表紙は所蔵館によって異なることが… | This book portrays the life of Wang Yutuo, a defector from … | 0.42 |
| [885b2436](https://tokyotaiwanradar.com/ja/events/885b2436-6c39-480c-99aa-d2fe97ca2b92) | ndl_opensearch | description_en | Published in: Wedge 2026年8月  雑誌 Wedge 巻号 38巻8号(通号448) 2026年… | This book explores the influence of Japan through its archi… | 0.45 |
| [6ce4e83b](https://tokyotaiwanradar.com/ja/events/6ce4e83b-687d-40d4-b6a6-ce702e944a0c) | ndl_opensearch | description_en | Published in: タイ国情報 2026年5月  雑誌 タイ国情報 巻号 60巻3号 2026年5月 記事 暹… | This book explores the history of Taiwan tea exported to Si… | 0.41 |
| [738fdb62](https://tokyotaiwanradar.com/ja/events/738fdb62-e5c6-441c-bc4d-b1f80234464e) | ndl_opensearch | description_en | Published in: 正論 2026年10月  雑誌 正論 巻号 (通号663) 2026年10月 記事 台湾代… | This article details the absence of the Taiwan representati… | 0.51 |
| [5cc0d8dc](https://tokyotaiwanradar.com/ja/events/5cc0d8dc-0898-454e-951f-1f248c725231) | ndl_opensearch | description_en | Published in: アジア経済 2026年6月  雑誌 アジア経済 巻号 67巻2号 2026年6月 記事 1… | This book explores the transition in environmental policy b… | 0.56 |
| [8bbaec7f](https://tokyotaiwanradar.com/ja/events/8bbaec7f-a0ed-4b30-93be-694e5e998495) | ndl_opensearch | description_en | Published in: 中央公論 2026年7月  雑誌 中央公論 巻号 140巻7号(通号1712) 2026年… | This book examines the ability of the US and its allies to … | 0.48 |
| [6f3b51d4](https://tokyotaiwanradar.com/ja/events/6f3b51d4-3f4b-410c-a32c-5be7c71c512c) | ndl_opensearch | description_en | 文書・図像類 日本の台湾統治と植民地モダンを考える (アジア・太平洋研究センター主催, 国際地域文化研究科共催講演会)… | This lecture will examine Japan's rule over Taiwan and its … | 0.41 |
| [de815987](https://tokyotaiwanradar.com/ja/events/de815987-aa05-4929-bc64-41991773bf0f) | ndl_opensearch | description_en | 記事 蔡英文政権期台湾の対米価値外交と米議会における受容 -台湾旅行法と台湾強靭性強化法（TERA）を事例に- 記事を… | This paper examines Taiwan's value diplomacy towards the U.… | 0.48 |
| [4a8eb5c6](https://tokyotaiwanradar.com/ja/events/4a8eb5c6-9e14-46d1-823a-04107c960d26) | ndl_opensearch | description_en | Published in: 法学協会雑誌 2026年7月  雑誌 法学協会雑誌 巻号 143巻7号 2026年7月 記… | This study compares the legal principles regarding the free… | 0.57 |
| [b91b7c4d](https://tokyotaiwanradar.com/ja/events/b91b7c4d-11d8-4d27-8102-f298cd1e085b) | ndl_opensearch | description_en | Published in: 美術手帖 2026年10月  雑誌 美術手帖 巻号 78巻1111号 2026年10月 記… | This article explores the history of Taiwanese Indigenous a… | 0.48 |
| [42b78777](https://tokyotaiwanradar.com/ja/events/42b78777-81d0-4557-a192-be6334baa84e) | ndl_opensearch | description_en | Published in: 美術手帖 2026年10月  雑誌 美術手帖 巻号 78巻1111号 2026年10月 記… | This feature explores the current state of Taiwanese contem… | 0.52 |
| [399a6b58](https://tokyotaiwanradar.com/ja/events/399a6b58-7105-4fd0-b246-28eb2a61384e) | ndl_opensearch | description_en | 図書 台湾、街歩きガイド。 : &Taiwan (MAGAZINE HOUSE MOOK) 図書を表すアイコン 表紙は… | This book is a guide to street walking in Taiwan. Published… | 0.55 |
| [d9cbfcec](https://tokyotaiwanradar.com/ja/events/d9cbfcec-3d3a-4b21-9eac-2781b519e573) | ndl_opensearch | description_en | 記事 産後ケアにおける医療福祉環境に関する研究（その2）：台湾産後護理之家の建築および利用実態 32 82 記事を表す… | This research explores the architecture and utilization of … | 0.59 |
| [cf518500](https://tokyotaiwanradar.com/ja/events/cf518500-fd0f-4942-be43-77a99e2b6cc1) | gguide_tv | description_zh | 描繪亞洲歌姬鄧麗君生平的劇集第4集將在日本首次播出。觀眾可以欣賞到她的名曲《時光流逝》等演唱場景。演員包括米雪兒·陳和… | 本剧描绘了亚洲歌姬特蕾莎·腾的生平，第4集将在日本首次播出。观众可以欣赏到她的歌唱场景以及与故乡的互动故事。该剧将于6… | 0.67 |
| [b1762c14](https://tokyotaiwanradar.com/ja/events/b1762c14-8e58-48fb-a4dc-8f2b0a12e0f0) | hanmoto | description_zh | 【內容紹介】 紹介 台灣民主化運動の源流にもあたる、百年前の「台灣が最も輝いていた時代」（著者）を活寫する、巨匠による… | 本書是描寫台灣民主化運動源流的歷史小說，作者陳耀昌生動地描繪了台灣「最輝煌的時代」。他專注於台灣原住民族的作品，並有許… | 0.61 |
| [3995e531](https://tokyotaiwanradar.com/ja/events/3995e531-4ebe-403a-ac4d-f1bc7119c5c9) | ndl_opensearch | description_zh | 図書 暮らしや文化を知ればもっと好きになる！ 台灣の教科書 図書を表すアイコン 暮らしや文化を知ればもっと好きになる！… | 本書從多個角度探討台灣的魅力，介紹文化、飲食、建築和歷史等。透過美麗的照片，描繪台灣的精神性和日常風景，讓讀者渴望親自… | 0.55 |
| [a07b5224](https://tokyotaiwanradar.com/ja/events/a07b5224-a483-4dbd-a919-c9388aad1060) | ndl_opensearch | description_zh | 著者: 門間 理良  <p><p><ul><li>タイトル：米中首脳會談で取り上げられた台灣</li><li>タイトル… | 本書探討了在美中首腦會談中提到的台灣相關內容。作者門間理良討論了台灣的現狀及其在國際關係中的重要性。 | 0.52 |
| [067c1bfa](https://tokyotaiwanradar.com/ja/events/067c1bfa-86b8-4b28-9150-f367dd617afb) | ndl_opensearch | description_zh | 図書 台灣現代住宅における環境的・社會的取り組み : 調査研究報告書 図書を表すアイコン 台灣現代住宅における環境的・… | 本報告書總結了對台灣現代住宅中環境與社會性努力的調查研究。作者包括市川紘司等專家。 | 0.51 |
| [4693fcc6](https://tokyotaiwanradar.com/ja/events/4693fcc6-5256-46f0-82f6-f412d78e8e4b) | ndl_opensearch | description_zh | 記事 pdfを表すアイコン デジタルデータあり（HERMES-IR（一橋大學機関リポジトリ）） すぐに読む 學術機関リ… | 本研究探討台灣更生保護制度的官民協作方式，並與日本的保護司制度進行比較。作者柯郁芸對此主題進行了詳細的分析。 | 0.47 |
| [07d9cee7](https://tokyotaiwanradar.com/ja/events/07d9cee7-e333-4e87-ab56-ecccfcca9035) | ndl_opensearch | description_zh | 図書 台灣からの亡命者王育徳の矜持 : 一生を祖國の夜明けに捧ぐ 図書を表すアイコン 表紙は所蔵館によって異なることが… | 本書描繪了來自台灣的亡命者王育德的生活及其對祖國的情感。作者近藤明理探討了王育德的矜持以及他為祖國的曙光奉獻的一生。 | 0.60 |
| [885b2436](https://tokyotaiwanradar.com/ja/events/885b2436-6c39-480c-99aa-d2fe97ca2b92) | ndl_opensearch | description_zh | 刊載期刊：Wedge 2026年8月  雑誌 Wedge 巻号 38巻8号(通号448) 2026年8月 記事 台灣で… | 本書透過台灣的日本建築與產業遺產，探討日本的影響。作者片倉佳史提供了在日台新時代下的觀點。 | 0.46 |
| [738fdb62](https://tokyotaiwanradar.com/ja/events/738fdb62-e5c6-441c-bc4d-b1f80234464e) | ndl_opensearch | description_zh | 刊載期刊：正論 2026年10月  雑誌 正論 巻号 (通号663) 2026年10月 記事 台灣代表が欠席…長崎..… | 本文詳細描述了台灣代表缺席長崎和平典禮的情況。作者村上政俊探討了這一問題的背景及其影響。 | 0.52 |
| [5cc0d8dc](https://tokyotaiwanradar.com/ja/events/5cc0d8dc-0898-454e-951f-1f248c725231) | ndl_opensearch | description_zh | 刊載期刊：アジア経済 2026年6月  雑誌 アジア経済 巻号 67巻2号 2026年6月 記事 1979年「台灣地區… | 本書探討了1979年制定的「台灣地區環境保護方案」所帶來的環境政策變遷。作者寺尾忠能詳細論述了從環境衛生到環境保護的轉… | 0.50 |
| [8bbaec7f](https://tokyotaiwanradar.com/ja/events/8bbaec7f-a0ed-4b30-93be-694e5e998495) | ndl_opensearch | description_zh | 刊載期刊：中央公論 2026年7月  雑誌 中央公論 巻号 140巻7号(通号1712) 2026年7月 記事 対中抑… | 本書透過伊朗戰爭的教訓，探討美國及其盟國保護台灣的能力。作者艾克·弗雷曼提出了從對中遏制的角度看待的重要問題。 | 0.43 |
| [6f3b51d4](https://tokyotaiwanradar.com/ja/events/6f3b51d4-3f4b-410c-a32c-5be7c71c512c) | ndl_opensearch | description_zh | 文書・図像類 日本の台灣統治と植民地モダンを考える (アジア・太平洋研究センター主催, 國際地域文化研究科共催講演會)… | 本次講座將探討日本對台灣的統治及其影響，並討論殖民時代的現代性。由亞洲太平洋研究中心主辦，國際地域文化研究科共辦。 | 0.42 |
| [de815987](https://tokyotaiwanradar.com/ja/events/de815987-aa05-4929-bc64-41991773bf0f) | ndl_opensearch | description_zh | 記事 蔡英文政権期台灣の対米価値外交と米議會における受容 -台灣旅行法と台灣強靭性強化法（TERA）を事例に- 記事を… | 本論文探討蔡英文政府期間台灣的對美外交價值觀及其在美國國會的接受情況。特別以台灣旅行法與台灣韌性強化法（TERA）為例… | 0.51 |
| [b91b7c4d](https://tokyotaiwanradar.com/ja/events/b91b7c4d-11d8-4d27-8102-f298cd1e085b) | ndl_opensearch | description_zh | 刊載期刊：美術手帖 2026年10月  雑誌 美術手帖 巻号 78巻1111号 2026年10月 記事 まなざされる側… | 本文探討了台灣原住民藝術的歷史及其表現的變遷。作者那高・卜沌論述了原住民藝術如何演變為主體性的表達。 | 0.36 |
| [42b78777](https://tokyotaiwanradar.com/ja/events/42b78777-81d0-4557-a192-be6334baa84e) | ndl_opensearch | description_zh | 刊載期刊：美術手帖 2026年10月  雑誌 美術手帖 巻号 78巻1111号 2026年10月 記事 CROSS T… | 本特集探討台灣現代美術的現狀及其背後的因素。作者們思考台灣的藝術場景是如何持續演變，以及這種「熱」的源泉是什麼。 | 0.49 |
| [399a6b58](https://tokyotaiwanradar.com/ja/events/399a6b58-7105-4fd0-b246-28eb2a61384e) | ndl_opensearch | description_zh | 図書 台灣、街歩きガイド。 : &Taiwan (MAGAZINE HOUSE MOOK) 図書を表すアイコン 表紙は… | 這本書是關於台灣街道漫遊的指南。出版社是マガジンハウス，介紹了台灣的魅力。 | 0.53 |
| [d9cbfcec](https://tokyotaiwanradar.com/ja/events/d9cbfcec-3d3a-4b21-9eac-2781b519e573) | ndl_opensearch | description_zh | 記事 産後ケアにおける医療福祉環境に関する研究（その2）：台灣産後護理之家の建築および利用実態 32 82 記事を表す… | 本研究探討台灣產後護理之家之建築及其使用實態。作者江文菁將論述醫療福祉環境的重要性，並透過具體案例揭示其實際情況。 | 0.62 |
| [3511e329](https://tokyotaiwanradar.com/ja/events/3511e329-2431-4b3c-b447-459c484332d4) | amayaza | event_form | ["screening_with_talk"] | ["screening"] | — |
| [ad098e66](https://tokyotaiwanradar.com/ja/events/ad098e66-a3b1-4e30-bb04-c82ee89c6015) | eslite_spectrum | event_form | ["networking"] | ["workshop"] | — |
| [c017a7c8](https://tokyotaiwanradar.com/ja/events/c017a7c8-47ea-482b-a1c8-2b44fe7122bf) | google_news_rss | event_form | ["screening_with_talk"] | ["broadcast"] | — |
| [896eac1c](https://tokyotaiwanradar.com/ja/events/896eac1c-55bc-4c31-91ba-a01d442be3c5) | iwafu | event_form | ["other"] | ["competition"] | — |
| [4a0203b2](https://tokyotaiwanradar.com/ja/events/4a0203b2-4d38-4029-ba5c-b3fe6120f114) | nittai_toumonkai | event_form | ["lecture", "networking"] | ["lecture"] | — |
| [796a10c3](https://tokyotaiwanradar.com/ja/events/796a10c3-193f-4e8a-b2c7-5f1b88a549cf) | note_creators | event_form | ["broadcast"] | ["other"] | — |
| [4e4c0ba6](https://tokyotaiwanradar.com/ja/events/4e4c0ba6-c0ec-4f24-9bb2-1fb165d6655a) | prtimes | event_form | ["other"] | ["market"] | — |
| [dfb490c8](https://tokyotaiwanradar.com/ja/events/dfb490c8-a520-43dd-a8c0-ec9dff38d7f1) | taiwanshi | event_form | ["conference", "lecture"] | ["conference"] | — |
| [b3ee3ec8](https://tokyotaiwanradar.com/ja/events/b3ee3ec8-c9d5-41f4-bee8-f0615747587b) | ftip | name_en | Minpaku Special Exhibition 'Formosa ∞ Art - The Present of … | Minpaku Special Exhibition 'Formosa∞Art - The Present of Ta… | 0.84 |
| [cf518500](https://tokyotaiwanradar.com/ja/events/cf518500-fd0f-4942-be43-77a99e2b6cc1) | gguide_tv | name_en | The People Who Loved Teresa Teng Episode 4: 'Pride of Paren… | Teresa Teng: The People Who Loved the Diva Episode 4 'Pride… | 0.84 |
| [eadd35c3](https://tokyotaiwanradar.com/ja/events/eadd35c3-cf78-49dd-9f9c-a36f447a13ac) | hakusuisha | name_en | Emergency Signing Event for 'Romance' by Sho Hasumi at Kino… | [Emergency Event on 7/1] Sho Hasumi's Signing Event for 'Ro… | 0.76 |
| [b1762c14](https://tokyotaiwanradar.com/ja/events/b1762c14-8e58-48fb-a4dc-8f2b0a12e0f0) | hanmoto | name_en | [New Release]Dawn of Taiwan | Dawn of Taiwan | 0.71 |
| [885b2436](https://tokyotaiwanradar.com/ja/events/885b2436-6c39-480c-99aa-d2fe97ca2b92) | ndl_opensearch | name_en | [New Release][Periodical Article]The Image of 'Japan' in Ta… | The Image of 'Japan' Reflected in Taiwan: Unraveling Throug… | 0.80 |
| [6ce4e83b](https://tokyotaiwanradar.com/ja/events/6ce4e83b-687d-40d4-b6a6-ce702e944a0c) | ndl_opensearch | name_en | [New Release][Periodical Article]Taiwan Tea Exported to Siam | Taiwan Tea Exported to Siam | 0.63 |
| [738fdb62](https://tokyotaiwanradar.com/ja/events/738fdb62-e5c6-441c-bc4d-b1f80234464e) | ndl_opensearch | name_en | [New Release][Periodical Article]Taiwan Representative Abse… | Taiwan Representative's Absence... The Failure of the Nagas… | 0.82 |
| [8bbaec7f](https://tokyotaiwanradar.com/ja/events/8bbaec7f-a0ed-4b30-93be-694e5e998495) | ndl_opensearch | name_en | [New Release][Periodical Article]Lessons from the Iran War … | Lessons from the Iran War for Deterring China: Can the US a… | 0.83 |
| [4a8eb5c6](https://tokyotaiwanradar.com/ja/events/4a8eb5c6-9e14-46d1-823a-04107c960d26) | ndl_opensearch | name_en | [New Release][Periodical Article]A Comparative Study on the… | A Comparative Legal Study on the Freedom of Workers to Resi… | 0.75 |
| [b91b7c4d](https://tokyotaiwanradar.com/ja/events/b91b7c4d-11d8-4d27-8102-f298cd1e085b) | ndl_opensearch | name_en | [New Release][Periodical Article]From Being Observed to Bec… | From Being Observed to Becoming the Narrator: The Journey o… | 0.84 |
| [42b78777](https://tokyotaiwanradar.com/ja/events/42b78777-81d0-4557-a192-be6334baa84e) | ndl_opensearch | name_en | [New Release][Periodical Article]CROSS TALK Continuing Upda… | CROSS TALK Continuing Updates in Taiwanese Contemporary Art… | 0.85 |
| [070943e5](https://tokyotaiwanradar.com/ja/events/070943e5-8d84-4d28-8bc7-6b33c07b60f9) | peatix | name_en | Orchid Character Study Session No. 3: 'The Ferker Museum an… | Study Session on Orchid Characters Vol. 3: 'Ferkeel Museum … | 0.76 |
| [fd834f08](https://tokyotaiwanradar.com/ja/events/fd834f08-659e-4bc1-b5de-8a9ed18d0e1e) | rti_jp | name_en | Naruwan Hour (Monday) - Huh, Why Are There So Many Taiwanes… | Naruwan Hour (Monday) - Huh, why are there so many Taiwanes… | 0.85 |
| [0eff7c89](https://tokyotaiwanradar.com/ja/events/0eff7c89-d4fb-4200-963b-00313d2be430) | waseda_taiwan | name_en | 1st Taiwan Research Book Salon | 1st Taiwan Studies Book Salon | 0.78 |
| [cf518500](https://tokyotaiwanradar.com/ja/events/cf518500-fd0f-4942-be43-77a99e2b6cc1) | gguide_tv | name_zh | 愛著歌姬的人的故事 第4話「父母的驕傲」（全48話） | 特蕾莎·腾：爱她的人们 第4集「父母的骄傲」（共48集） | 0.48 |
| [6434ea7b](https://tokyotaiwanradar.com/ja/events/6434ea7b-31b4-40ff-a886-8f6888ffc3a3) | gguide_tv | name_zh | 花比花更美的爺爺 第一季 法國・台灣篇＃3 | 花よりおじいさん 第一季 法國・台灣篇＃3 | 0.61 |
| [85a12f66](https://tokyotaiwanradar.com/ja/events/85a12f66-0570-46bc-859f-f4d83fbc3c2d) | gguide_tv | name_zh | 《散步星期六：高田和溫水的路線巴士！埼玉的台灣×夜川越》 | 《隨便星期六：高橋與溫水的路線巴士！埼玉的台灣×夜川越》 | 0.83 |
| [dbda1a09](https://tokyotaiwanradar.com/ja/events/dbda1a09-6ac9-44ac-9cec-cc46fb231f79) | google_news_rss | name_zh | 再次下跌至1美元160日元，日美的協調匯率干預效果薄弱―台灣媒體 - Record China | 再次跌至1美元160日元，日美的协同汇率干预效果微薄——台湾媒体 - Record China | 0.81 |
| [b1762c14](https://tokyotaiwanradar.com/ja/events/b1762c14-8e58-48fb-a4dc-8f2b0a12e0f0) | hanmoto | name_zh | [新刊出版]台灣的黎明 | 台灣的黎明 | 0.71 |
| [885b2436](https://tokyotaiwanradar.com/ja/events/885b2436-6c39-480c-99aa-d2fe97ca2b92) | ndl_opensearch | name_zh | [新刊出版][期刊專文]從建築與產業遺產解讀的「日本」在台灣的映像 | 從建築與產業遺產解讀的「日本」在台灣的映像 | 0.83 |
| [6ce4e83b](https://tokyotaiwanradar.com/ja/events/6ce4e83b-687d-40d4-b6a6-ce702e944a0c) | ndl_opensearch | name_zh | [新刊出版][期刊專文]出口到暹羅的台灣茶 | 出口到暹羅的台灣茶 | 0.69 |
| [738fdb62](https://tokyotaiwanradar.com/ja/events/738fdb62-e5c6-441c-bc4d-b1f80234464e) | ndl_opensearch | name_zh | [新刊出版][期刊專文]台灣代表缺席…長崎和平典禮的失敗 | 台灣代表缺席…長崎和平典禮的失敗 | 0.79 |
| [8bbaec7f](https://tokyotaiwanradar.com/ja/events/8bbaec7f-a0ed-4b30-93be-694e5e998495) | ndl_opensearch | name_zh | [新刊出版][期刊專文]對中抑止的伊朗戰爭教訓：美國和盟國能否保護台灣 | 對中遏制的伊朗戰爭教訓：美國和盟國能否保護台灣 | 0.77 |
| [6f3b51d4](https://tokyotaiwanradar.com/ja/events/6f3b51d4-3f4b-410c-a32c-5be7c71c512c) | ndl_opensearch | name_zh | [新刊出版]思考日本對台灣統治與殖民地現代化的講座 (由亞洲太平洋研究中心主辦, 國際地域文化研究科共辦) | 探討日本對台灣的統治與殖民現代性 (由亞洲太平洋研究中心主辦，國際地域文化研究科共辦講座) | 0.80 |
| [b91b7c4d](https://tokyotaiwanradar.com/ja/events/b91b7c4d-11d8-4d27-8102-f298cd1e085b) | ndl_opensearch | name_zh | [新刊出版][期刊專文]從被觀察者到講述者：台灣原住民藝術的歷程 | 從被觀察者到講述者：台灣原住民藝術的歷程 | 0.83 |
| [ad51d089](https://tokyotaiwanradar.com/ja/events/ad51d089-d48a-415a-ac00-6c765debada5) | prtimes | name_zh | 盛岡發！台灣商業研討會 | 台灣商業研討會 | 0.82 |
| [fd834f08](https://tokyotaiwanradar.com/ja/events/fd834f08-659e-4bc1-b5de-8a9ed18d0e1e) | rti_jp | name_zh | ナルワン時光（星期一） - 哎，為什麼有這麼多台灣人?! 現在，台灣人最喜愛的日本地方城市 | ナルワン小时（星期一） - 哎，为什么有这么多台湾人?! 现在，台湾人最喜欢的日本地方城市 | 0.71 |


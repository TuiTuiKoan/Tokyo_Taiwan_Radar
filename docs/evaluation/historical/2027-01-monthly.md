# 歷史事件回測 — 2027-01-01

- 樣本：100 筆（母體 2543 筆：有效、母事件、建立超過 30 天），依來源分層，seed 202701
- 比較欄位：name_zh, name_en, description_zh, description_en, category, event_form；電影片名屬於查詢型評估，不比較
- 花費：$0.3011（估計）
- 略過（raw 文字為空或 LLM 錯誤）：0

## 總覽

| 欄位 | 一致 | 保護命中 | 沉默漂移 | GPT 倒退 |
|---|---|---|---|---|
| category | 41 | 5 | 48 | 2 |
| description_en | 70 | 7 | 18 | 0 |
| description_zh | 69 | 8 | 18 | 0 |
| event_form | 64 | 0 | 10 | 0 |
| name_en | 60 | 4 | 14 | 0 |
| name_zh | 58 | 6 | 14 | 0 |
| **合計** | **362** | **30** | **122** | **2** |

- **保護命中**：LLM 現在會給出不同答案，但 `field_corrections` 鎖住了既有值，保護機制正常。
- **沉默漂移**：值不同、沒有鎖、兩邊都有值。可能是舊資料錯了，也可能是 prompt 改變了判斷；列入下方人工檢查清單。
- **GPT 倒退**：新輸出變空，或 category 退回 `senses`。需要對照 annotator 的 git 歷史找原因。

## GPT 倒退（2）

| 事件 | source | 欄位 | 目前值 | 重跑結果 | 分數 |
|---|---|---|---|---|---|
| [5f856354](https://tokyotaiwanradar.com/ja/events/5f856354-3969-4124-892c-d10bd45b4e4f) | eplus | category | ["senses"] | [] | — |
| [e48c1866](https://tokyotaiwanradar.com/ja/events/e48c1866-9ff2-479b-88ad-04d396e5b95f) | google_news_rss | category | ["senses"] | [] | — |

## 沉默漂移：人工檢查清單（122）

| 事件 | source | 欄位 | 目前值 | 重跑結果 | 分數 |
|---|---|---|---|---|---|
| [76bca2dd](https://tokyotaiwanradar.com/ja/events/76bca2dd-584e-4f42-88d6-de3cb588fb0f) | artistcafe | category | ["art", "lecture", "report"] | ["lecture"] | — |
| [e4fa8abd](https://tokyotaiwanradar.com/ja/events/e4fa8abd-6374-4d20-b2fa-5287b3d8f4b6) | asahiculture | category | ["tea_alcohol"] | ["tea_alcohol", "lifestyle_food"] | — |
| [3ed14cb7](https://tokyotaiwanradar.com/ja/events/3ed14cb7-e048-48a9-817c-aba5fb772c41) | eslite_spectrum | category | ["lecture", "books_media", "geopolitics", "history"] | ["lecture", "books_media"] | — |
| [337fe991](https://tokyotaiwanradar.com/ja/events/337fe991-ceeb-445c-9005-c4052b30df73) | eslite_spectrum | category | ["lecture", "books_media", "geopolitics"] | ["lecture"] | — |
| [822a34a1](https://tokyotaiwanradar.com/ja/events/822a34a1-796f-4eaf-9fa9-48f6932e5ecd) | gguide_tv | category | ["documentary", "geopolitics", "history", "tv_program"] | ["documentary", "geopolitics"] | — |
| [c99b8072](https://tokyotaiwanradar.com/ja/events/c99b8072-3642-44b2-90dc-55502379090e) | gguide_tv | category | ["competition", "tv_program"] | ["competition"] | — |
| [e8d996d5](https://tokyotaiwanradar.com/ja/events/e8d996d5-80f8-47a7-9c16-cce6dcacb848) | gguide_tv | category | ["tv_program", "geopolitics", "history"] | ["tv_program", "geopolitics"] | — |
| [859c1914](https://tokyotaiwanradar.com/ja/events/859c1914-bd05-4772-ac2c-8497815ac618) | gguide_tv | category | ["documentary", "tv_program"] | ["documentary", "geopolitics"] | — |
| [8968f90f](https://tokyotaiwanradar.com/ja/events/8968f90f-03a5-4531-a8d5-678cfe587b4b) | go_taiwan | category | ["art", "lecture", "geopolitics"] | ["art", "exhibition"] | — |
| [78d5daa3](https://tokyotaiwanradar.com/ja/events/78d5daa3-fe61-4658-b3d2-0bd73c7f1f39) | google_news_rss | category | ["business", "healthcare", "report"] | ["business", "healthcare"] | — |
| [105d754a](https://tokyotaiwanradar.com/ja/events/105d754a-da88-419e-974b-31daf2299777) | google_news_rss | category | ["tv_program", "geopolitics"] | ["tv_program"] | — |
| [35b1e6bb](https://tokyotaiwanradar.com/ja/events/35b1e6bb-794d-41f9-b009-164b9ed444ae) | google_news_rss | category | ["movie", "lecture", "geopolitics", "history", "report"] | ["movie"] | — |
| [f6ccf6bf](https://tokyotaiwanradar.com/ja/events/f6ccf6bf-50a6-4097-a939-fe4ae2a5e3d0) | hakusuisha | category | ["books_media", "lecture"] | ["lecture"] | — |
| [10fb8d52](https://tokyotaiwanradar.com/ja/events/10fb8d52-6387-42cd-ac26-6405710890be) | hanmoto | category | ["geopolitics"] | ["books_media", "geopolitics"] | — |
| [2ea00caf](https://tokyotaiwanradar.com/ja/events/2ea00caf-9ad4-432b-bfde-443edc52a875) | hanmoto | category | ["geopolitics", "lecture", "history"] | ["lecture", "geopolitics"] | — |
| [f73ebe33](https://tokyotaiwanradar.com/ja/events/f73ebe33-0eca-4741-8c85-df4f9e5d6591) | iwafu | category | ["movie", "documentary", "lecture"] | ["movie", "documentary"] | — |
| [81be14b8](https://tokyotaiwanradar.com/ja/events/81be14b8-eea3-4251-b82e-e82a387d1ec0) | iwafu | category | ["lifestyle_food", "tourism", "history"] | ["market", "lifestyle_food"] | — |
| [fd1d40f5](https://tokyotaiwanradar.com/ja/events/fd1d40f5-beeb-4ae6-8670-a8854984c9d6) | ks_cinema | category | ["senses"] | ["movie"] | — |
| [0188f1cc](https://tokyotaiwanradar.com/ja/events/0188f1cc-6ec2-4905-ada6-e856f8796909) | ks_cinema | category | ["movie", "geopolitics", "history", "report"] | ["movie", "exhibition"] | — |
| [807069ac](https://tokyotaiwanradar.com/ja/events/807069ac-deb2-4632-aa0b-657c8c0751bd) | ndl_opensearch | category | ["literature"] | ["books_media", "literature"] | — |
| [9c343b4a](https://tokyotaiwanradar.com/ja/events/9c343b4a-1143-4342-9565-f097acf605da) | ndl_opensearch | category | ["geopolitics"] | ["lecture", "geopolitics"] | — |
| [b04dcb24](https://tokyotaiwanradar.com/ja/events/b04dcb24-75ee-46c5-a5d9-2e9194349d48) | ndl_opensearch | category | ["senses"] | ["geopolitics", "lecture"] | — |
| [0b9b094d](https://tokyotaiwanradar.com/ja/events/0b9b094d-c8eb-4e6d-ab10-51bc480046fd) | ndl_opensearch | category | ["senses"] | ["books_media"] | — |
| [067c1bfa](https://tokyotaiwanradar.com/ja/events/067c1bfa-86b8-4b28-9150-f367dd617afb) | ndl_opensearch | category | ["academic", "report"] | ["academic"] | — |
| [3bf62e7c](https://tokyotaiwanradar.com/ja/events/3bf62e7c-8cec-4920-87b5-bb5ea582246d) | ndl_opensearch | category | ["geopolitics", "academic"] | ["geopolitics", "history", "academic"] | — |
| [beb0a42e](https://tokyotaiwanradar.com/ja/events/beb0a42e-4300-4e2b-b601-1b4a03efdfa3) | ndl_opensearch | category | ["books_media"] | ["books_media", "geopolitics"] | — |
| [da89918f](https://tokyotaiwanradar.com/ja/events/da89918f-6afe-423a-9e4f-6ab6d1e6947d) | ndl_opensearch | category | ["books_media"] | ["books_media", "taiwan_japan"] | — |
| [dedf08cc](https://tokyotaiwanradar.com/ja/events/dedf08cc-5184-42b1-ac7f-eafeaa9f1e30) | ndl_opensearch | category | ["lecture", "geopolitics"] | ["books_media", "geopolitics"] | — |
| [9addb3ea](https://tokyotaiwanradar.com/ja/events/9addb3ea-7fe3-43ed-8ea8-8fae73cd05a4) | ndl_opensearch | category | ["indigenous"] | ["lecture", "indigenous"] | — |
| [24d75652](https://tokyotaiwanradar.com/ja/events/24d75652-e475-4481-a7b4-0c00732ce87c) | ndl_opensearch | category | ["geopolitics", "human_rights"] | ["books_media", "gender"] | — |
| [c705dfeb](https://tokyotaiwanradar.com/ja/events/c705dfeb-866f-4c14-9f65-52547ec1cee8) | ndl_opensearch | category | ["taiwan_mandarin", "geopolitics", "history"] | ["books_media"] | — |
| [a504ce93](https://tokyotaiwanradar.com/ja/events/a504ce93-9973-4fcc-9956-d3a6f4dd2278) | ndl_opensearch | category | ["books_media"] | ["books_media", "tourism"] | — |
| [ab964e18](https://tokyotaiwanradar.com/ja/events/ab964e18-a3e3-467d-8426-b7012648f8d9) | ndl_opensearch | category | ["lecture"] | ["books_media", "art"] | — |
| [8f228754](https://tokyotaiwanradar.com/ja/events/8f228754-a2f8-4337-a9f3-185c1da9ffdd) | ndl_opensearch | category | ["geopolitics", "history"] | ["geopolitics", "academic"] | — |
| [7081cd2c](https://tokyotaiwanradar.com/ja/events/7081cd2c-6795-491d-9a06-81de41a534e5) | ndl_opensearch | category | ["senses"] | ["academic"] | — |
| [b05bf122](https://tokyotaiwanradar.com/ja/events/b05bf122-776b-43be-9862-6e2e52c084f7) | ndl_opensearch | category | ["geopolitics", "business"] | ["business", "taiwan_japan"] | — |
| [481ecec1](https://tokyotaiwanradar.com/ja/events/481ecec1-ed93-4c34-a958-844c06b6687d) | note_creators | category | ["workshop", "lecture"] | ["lecture"] | — |
| [2234ff97](https://tokyotaiwanradar.com/ja/events/2234ff97-d6c4-4f94-b94f-01fc9fffb1a7) | note_creators | category | ["lifestyle_food", "taiwan_japan"] | ["lifestyle_food", "market"] | — |
| [f224887b](https://tokyotaiwanradar.com/ja/events/f224887b-fbcf-4c6c-9d0a-933cab178ba7) | note_creators | category | ["lifestyle_food", "lecture"] | ["lifestyle_food"] | — |
| [42e163b8](https://tokyotaiwanradar.com/ja/events/42e163b8-d38f-440a-907b-7b8fa63c826e) | prtimes | category | ["retail"] | ["lifestyle_food", "tea_alcohol"] | — |
| [7446190c](https://tokyotaiwanradar.com/ja/events/7446190c-64ad-4273-adbe-48f14be1cb0b) | taiwan_cultural_center | category | ["senses", "performing_arts", "exhibition", "lecture"] | ["exhibition", "lecture", "movie", "performing_arts"] | — |
| [00ae1ea8](https://tokyotaiwanradar.com/ja/events/00ae1ea8-e6af-462f-b49d-2b5068adc6ce) | taiwanshi | category | ["academic", "lecture", "geopolitics"] | ["academic", "lecture"] | — |
| [4d83da6f](https://tokyotaiwanradar.com/ja/events/4d83da6f-30df-41cf-b799-2edc8a903c67) | tiff_jp | category | ["movie", "competition", "history"] | ["movie"] | — |
| [25866897](https://tokyotaiwanradar.com/ja/events/25866897-d05a-456f-af32-0d8913661aa8) | tokyoartbeat | category | ["senses"] | ["art", "exhibition"] | — |
| [2d14286b](https://tokyotaiwanradar.com/ja/events/2d14286b-973d-4cbc-ba2d-a4c187332e0c) | tokyoartbeat | category | ["exhibition"] | ["art", "exhibition"] | — |
| [06ce84f5](https://tokyotaiwanradar.com/ja/events/06ce84f5-d25f-4c8d-b75d-cf444b2553ea) | tsutaya_portal | category | ["retail"] | ["retail", "design_craft"] | — |
| [39dcf726](https://tokyotaiwanradar.com/ja/events/39dcf726-9f33-430c-816f-d8fa4200186f) | waseda_taiwan | category | ["lecture", "geopolitics", "report"] | ["lecture", "geopolitics"] | — |
| [d166962e](https://tokyotaiwanradar.com/ja/events/d166962e-e00b-49bc-b853-1aca1b3747d3) | wuext_waseda | category | ["academic", "lecture", "geopolitics"] | ["lecture"] | — |
| [2ea00caf](https://tokyotaiwanradar.com/ja/events/2ea00caf-9ad4-432b-bfde-443edc52a875) | hanmoto | description_en | 【内容紹介】 紹介 アメリカの紛争への日本の関与をブロックしてきた９条を自ら壊す愚行 中国のコアエリア海域接近への警告… | This event features author Eizo Nishio discussing the chang… | 0.54 |
| [807069ac](https://tokyotaiwanradar.com/ja/events/807069ac-deb2-4632-aa0b-657c8c0751bd) | ndl_opensearch | description_en | 図書 台湾同志文学史 : 包摂するクィアネスの発見 図書を表すアイコン 表紙は所蔵館によって異なることがあります ヘル… | This book explores the rich history of queer literature in … | 0.50 |
| [b04dcb24](https://tokyotaiwanradar.com/ja/events/b04dcb24-75ee-46c5-a5d9-2e9194349d48) | ndl_opensearch | description_en | Published in: Newsweek 2026年6月30日  雑誌 Newsweek 巻号 41巻25号(通号… | This event explores how China's economic experiment on Hain… | 0.47 |
| [0541fe7d](https://tokyotaiwanradar.com/ja/events/0541fe7d-cdd5-4ebc-ac8f-c992bd67c6be) | ndl_opensearch | description_en | Published in: 祖国と青年 2026年6月  雑誌 祖国と青年 巻号 573号 2026年6月 記事 芦田… | This event will discuss the Ashida Revision and Civilian Cl… | 0.45 |
| [067c1bfa](https://tokyotaiwanradar.com/ja/events/067c1bfa-86b8-4b28-9150-f367dd617afb) | ndl_opensearch | description_en | 図書 台湾現代住宅における環境的・社会的取り組み : 調査研究報告書 図書を表すアイコン 台湾現代住宅における環境的・… | This book is a research report on environmental and social … | 0.53 |
| [3bf62e7c](https://tokyotaiwanradar.com/ja/events/3bf62e7c-8cec-4920-87b5-bb5ea582246d) | ndl_opensearch | description_en | Published in: Foreign affairs report 2026(7):2026.7  雑誌 For… | This book, authored by Rachel Metz, discusses U.S. military… | 0.54 |
| [da89918f](https://tokyotaiwanradar.com/ja/events/da89918f-6afe-423a-9e4f-6ab6d1e6947d) | ndl_opensearch | description_en | Published in: Wedge 2026年8月  雑誌 Wedge 巻号 38巻8号(通号448) 2026年… | Authored by Chisato Noguchi, this work conveys the feelings… | 0.45 |
| [dedf08cc](https://tokyotaiwanradar.com/ja/events/dedf08cc-5184-42b1-ac7f-eafeaa9f1e30) | ndl_opensearch | description_en | Published in: Wedge 2026年8月  雑誌 Wedge 巻号 38巻8号(通号448) 2026年… | This book examines the current situation of isolation and d… | 0.49 |
| [9addb3ea](https://tokyotaiwanradar.com/ja/events/9addb3ea-7fe3-43ed-8ea8-8fae73cd05a4) | ndl_opensearch | description_en | 記事 pdfを表すアイコン デジタルデータあり（愛知県立大学学術リポジトリ） すぐに読む 学術機関リポジトリデータベー… | This event explores the customs and culture of the Taiwanes… | 0.27 |
| [24d75652](https://tokyotaiwanradar.com/ja/events/24d75652-e475-4481-a7b4-0c00732ce87c) | ndl_opensearch | description_en | 記事 （書評）福永玄弥『性／生をめぐる闘争 台湾と韓国における性的マイノリティの運動と政治』 記事を表すアイコン デジ… | This book review discusses Fukunaga Genya's 'Struggles over… | 0.37 |
| [c705dfeb](https://tokyotaiwanradar.com/ja/events/c705dfeb-866f-4c14-9f65-52547ec1cee8) | ndl_opensearch | description_en | 図書 台湾語入門 新装復刻版〔音声ダウンロード方式〕 図書を表すアイコン 表紙は所蔵館によって異なることがあります ヘ… | This legendary Taiwanese language textbook by Wang Yude has… | 0.50 |
| [a504ce93](https://tokyotaiwanradar.com/ja/events/a504ce93-9973-4fcc-9956-d3a6f4dd2278) | ndl_opensearch | description_en | 図書 Ｄ１０ 地球の歩き方 台湾 ２０２７～２０２８ (地球の歩き方Ｄ アジア) 図書を表すアイコン Ｄ１０ 地球の歩… | The latest edition of the 'Earth Walks Guide' series is her… | 0.52 |
| [ab964e18](https://tokyotaiwanradar.com/ja/events/ab964e18-a3e3-467d-8426-b7012648f8d9) | ndl_opensearch | description_en | Published in: 美術手帖 2026年10月  雑誌 美術手帖 巻号 78巻1111号 2026年10月 記… | In this feature, Lai Yi-hsin, the director of the Taichung … | 0.41 |
| [8f228754](https://tokyotaiwanradar.com/ja/events/8f228754-a2f8-4337-a9f3-185c1da9ffdd) | ndl_opensearch | description_en | Published in: 月刊times 2026年10月  雑誌 月刊times 巻号 50巻3号 2026年10… | This article analyzes the security policy of the Takaiichi … | 0.51 |
| [9972411e](https://tokyotaiwanradar.com/ja/events/9972411e-403e-4608-8cfe-d07d09957a49) | ndl_opensearch | description_en | Published in: 交流 : 台湾情報誌 2026年10月  雑誌 交流 : 台湾情報誌 巻号 1023号 2… | This article provides a detailed explanation of the coopera… | 0.51 |
| [96021b3f](https://tokyotaiwanradar.com/ja/events/96021b3f-2b13-4d87-a442-1644df8a1f5b) | ndl_opensearch | description_en | Published in: Kogane 2026年9月  雑誌 Kogane 巻号 29号 2026年9月 記事 T… | This study reports two new species of the genus Adoretus fr… | 0.69 |
| [7081cd2c](https://tokyotaiwanradar.com/ja/events/7081cd2c-6795-491d-9a06-81de41a534e5) | ndl_opensearch | description_en | Published in: カレントアウェアネス 2026年9月20日  雑誌 カレントアウェアネス 巻号 369号 … | This article details the establishment and activities of th… | 0.61 |
| [b05bf122](https://tokyotaiwanradar.com/ja/events/b05bf122-776b-43be-9862-6e2e52c084f7) | ndl_opensearch | description_en | Published in: エコノミスト 104(29)=4918:2026.10.13-20  雑誌 エコノミスト … | This work explores the trend of Taiwanese startups entering… | 0.52 |
| [cb9e4789](https://tokyotaiwanradar.com/ja/events/cb9e4789-575e-4870-abc8-ba60d1a55836) | gguide_tv | description_zh | 《花よりおじいさん》第一季法國・台灣篇的第4集將播出。韓流明星李秀賢和76歲的資深演員們將造訪斯特拉斯堡的聖母院，驚嘆… | 這是一檔綜藝節目，韓流明星李秀智和四位平均年齡76歲的資深演員一起造訪斯特拉斯堡的聖母大教堂，驚嘆於其美麗的景象。請享… | 0.70 |
| [2ea00caf](https://tokyotaiwanradar.com/ja/events/2ea00caf-9ad4-432b-bfde-443edc52a875) | hanmoto | description_zh | 【內容紹介】 紹介 アメリカの紛争への日本の関與をブロックしてきた９条を自ら壊す愚行 中國のコアエリア海域接近への警告… | 本次活動將由作者西尾映三討論日本安全保障法制的變化及其影響。特別是，將詳細解釋台灣有事不會發生的原因，以及民族主義上升… | 0.49 |
| [807069ac](https://tokyotaiwanradar.com/ja/events/807069ac-deb2-4632-aa0b-657c8c0751bd) | ndl_opensearch | description_zh | 図書 台灣同志文學史 : 包摂するクィアネスの発見 図書を表すアイコン 表紙は所蔵館によって異なることがあります ヘル… | 本書探討台灣同志文學的豐富歷史，描繪包括同性戀在內的多樣性。作者紀大偉從酷兒的視角描繪出台灣的新公共歷史。 | 0.48 |
| [b04dcb24](https://tokyotaiwanradar.com/ja/events/b04dcb24-75ee-46c5-a5d9-2e9194349d48) | ndl_opensearch | description_zh | 刊載期刊：Newsweek 2026年6月30日  雑誌 Newsweek 巻号 41巻25号(通号1983) 202… | 本次活動將探討中國在海南島的經濟實驗如何與台灣併合相關。將討論可能影響台灣未來的政策和策略。 | 0.43 |
| [067c1bfa](https://tokyotaiwanradar.com/ja/events/067c1bfa-86b8-4b28-9150-f367dd617afb) | ndl_opensearch | description_zh | 図書 台灣現代住宅における環境的・社會的取り組み : 調査研究報告書 図書を表すアイコン 台灣現代住宅における環境的・… | 本書是關於台灣現代住宅中環境與社會性努力的調查研究報告書。作者包括市川紘司等專家。 | 0.54 |
| [3bf62e7c](https://tokyotaiwanradar.com/ja/events/3bf62e7c-8cec-4920-87b5-bb5ea582246d) | ndl_opensearch | description_zh | 刊載期刊：Foreign affairs report 2026(7):2026.7  雑誌 Foreign affa… | 本書由雷切爾·梅茨撰寫，探討美軍基地與戰時進入權的問題。特別聚焦於台灣危機與日澳基地的關係，深入分析東亞的現狀。 | 0.51 |
| [da89918f](https://tokyotaiwanradar.com/ja/events/da89918f-6afe-423a-9e4f-6ab6d1e6947d) | ndl_opensearch | description_zh | 刊載期刊：Wedge 2026年8月  雑誌 Wedge 巻号 38巻8号(通号448) 2026年8月 記事 激動の… | 作者野口千里傳達了在動盪時代中日本語世代的心情。本書描繪了台灣的實像，並提供了日台新時代的視角。 | 0.44 |
| [dedf08cc](https://tokyotaiwanradar.com/ja/events/dedf08cc-5184-42b1-ac7f-eafeaa9f1e30) | ndl_opensearch | description_zh | 刊載期刊：Wedge 2026年8月  雑誌 Wedge 巻号 38巻8号(通号448) 2026年8月 記事 孤立と… | 本書探討台灣面臨的孤立與分斷現狀，以及日本人如何能夠對台灣實現「報恩」。作者野嶋剛提供了日台關係的新視角。 | 0.52 |
| [9addb3ea](https://tokyotaiwanradar.com/ja/events/9addb3ea-7fe3-43ed-8ea8-8fae73cd05a4) | ndl_opensearch | description_zh | 記事 pdfを表すアイコン デジタルデータあり（愛知県立大學學術リポジトリ） すぐに読む 學術機関リポジトリデータベー… | 本活動將探討台灣泰雅族的風俗與文化。參訪桃園市復興鄉的角板山泰雅族聚落及台灣文獻館，提供學習當地傳統與文化的機會。 | 0.24 |
| [24d75652](https://tokyotaiwanradar.com/ja/events/24d75652-e475-4481-a7b4-0c00732ce87c) | ndl_opensearch | description_zh | 記事 （書評）福永玄彌『性／生をめぐる闘争 台灣と韓國における性的マイノリティの運動と政治』 記事を表すアイコン デジ… | 本書評探討福永玄弥的《性／生的鬥爭》，分析台灣與韓國的性少數運動與政治。作者嘉手川玲針對性別研究中的重要議題進行了深入… | 0.45 |
| [c705dfeb](https://tokyotaiwanradar.com/ja/events/c705dfeb-866f-4c14-9f65-52547ec1cee8) | ndl_opensearch | description_zh | 図書 台灣語入門 新裝復刻版〔音聲ダウンロード方式〕 図書を表すアイコン 表紙は所蔵館によって異なることがあります ヘ… | 王育德所著的傳奇台灣語教材重新出版，內容豐富，適合學習台灣語的基本發音和會話，並附有作者本人錄製的音頻資料。本書也探討… | 0.65 |
| [a504ce93](https://tokyotaiwanradar.com/ja/events/a504ce93-9973-4fcc-9956-d3a6f4dd2278) | ndl_opensearch | description_zh | 図書 Ｄ１０ 地球の歩き方 台灣 ２０２７～２０２８ (地球の歩き方Ｄ アジア) 図書を表すアイコン Ｄ１０ 地球の歩… | 《地球的行走方式》系列的最新版本登場。從台北、高雄、台中、台南等熱門城市到不為人知的地方小鎮，徹底調查最新的旅遊資訊、… | 0.49 |
| [ab964e18](https://tokyotaiwanradar.com/ja/events/ab964e18-a3e3-467d-8426-b7012648f8d9) | ndl_opensearch | description_zh | 刊載期刊：美術手帖 2026年10月  雑誌 美術手帖 巻号 78巻1111号 2026年10月 記事 頼依欣(台中市… | 本特集中，台中市立美術館館長頼依欣探討了新時代美術館中對話與參與的重要性。她提出了連結在野與制度的新策展方法，並對當代… | 0.52 |
| [8f228754](https://tokyotaiwanradar.com/ja/events/8f228754-a2f8-4337-a9f3-185c1da9ffdd) | ndl_opensearch | description_zh | 刊載期刊：月刊times 2026年10月  雑誌 月刊times 巻号 50巻3号 2026年10月 記事 「軍事大… | 本文分析高市政權的安全保障政策，探討日本提升圍繞台灣的戰爭危險性。作者巖谷陽次郎重新質疑日本走向軍事大國化的政策。 | 0.56 |
| [9972411e](https://tokyotaiwanradar.com/ja/events/9972411e-403e-4608-8cfe-d07d09957a49) | ndl_opensearch | description_zh | 刊載期刊：交流 : 台湾情報誌 2026年10月  雑誌 交流 : 台灣情報誌 巻号 1023号 2026年10月 記… | 本文詳細解釋了台灣與日本在防衛及安全保障方面的合作。作者陳建仁深入探討兩國的關係，並介紹具體的合作案例。 | 0.49 |
| [96021b3f](https://tokyotaiwanradar.com/ja/events/96021b3f-2b13-4d87-a442-1644df8a1f5b) | ndl_opensearch | description_zh | 刊載期刊：Kogane 2026年9月  雑誌 Kogane 巻号 29号 2026年9月 記事 Two new sp… | 本研究報告了來自台灣的Adoretus屬的兩個新物種，這些昆蟲屬於金龜子科。該文章發表在Kogane期刊上，作者為小林… | 0.59 |
| [7081cd2c](https://tokyotaiwanradar.com/ja/events/7081cd2c-6795-491d-9a06-81de41a534e5) | ndl_opensearch | description_zh | 刊載期刊：カレントアウェアネス 2026年9月20日  雑誌 カレントアウェアネス 巻号 369号 2026年9月20… | 本文詳細介紹了東京大學亞洲研究圖書館設立的台灣漢學資源中心(TRCCS)的設立經緯及其活動內容。作者板橋暁子強調了台灣… | 0.63 |
| [b05bf122](https://tokyotaiwanradar.com/ja/events/b05bf122-776b-43be-9862-6e2e52c084f7) | ndl_opensearch | description_zh | 刊載期刊：エコノミスト 104(29)=4918:2026.10.13-20  雑誌 エコノミスト 巻号 104(29… | 本作品探討台灣新創企業進軍日本市場的趨勢，並分析日台合作如何支持據點和投資資金。作者岸本千佳司在一個以經濟接近為主題的… | 0.48 |
| [337fe991](https://tokyotaiwanradar.com/ja/events/337fe991-ceeb-445c-9005-c4052b30df73) | eslite_spectrum | event_form | ["workshop"] | ["lecture"] | — |
| [ab7c4da1](https://tokyotaiwanradar.com/ja/events/ab7c4da1-d530-4efd-875e-190d29db0d1c) | google_news_rss | event_form | ["broadcast"] | ["other"] | — |
| [e177dd89](https://tokyotaiwanradar.com/ja/events/e177dd89-36f9-479d-b4f8-52ee9f641058) | koryu | event_form | ["networking"] | ["market"] | — |
| [0188f1cc](https://tokyotaiwanradar.com/ja/events/0188f1cc-6ec2-4905-ada6-e856f8796909) | ks_cinema | event_form | ["other"] | ["screening"] | — |
| [6e8be139](https://tokyotaiwanradar.com/ja/events/6e8be139-f9f9-46bb-b5ca-5ec94bd2ca6a) | nittai_toumonkai | event_form | ["conference", "lecture"] | ["lecture"] | — |
| [481ecec1](https://tokyotaiwanradar.com/ja/events/481ecec1-ed93-4c34-a958-844c06b6687d) | note_creators | event_form | ["workshop"] | ["lecture"] | — |
| [2234ff97](https://tokyotaiwanradar.com/ja/events/2234ff97-d6c4-4f94-b94f-01fc9fffb1a7) | note_creators | event_form | ["networking"] | ["market"] | — |
| [73cc59f0](https://tokyotaiwanradar.com/ja/events/73cc59f0-c4f6-4fcd-85a0-09292c82ee10) | peatix | event_form | ["lecture"] | ["workshop"] | — |
| [51f7cd44](https://tokyotaiwanradar.com/ja/events/51f7cd44-1a45-4f01-af24-0d6750536f41) | taiwan_cultural_center | event_form | ["screening_with_talk"] | ["screening", "lecture"] | — |
| [f5ce22ed](https://tokyotaiwanradar.com/ja/events/f5ce22ed-9013-44ea-9eee-c29776129c6f) | taiwan_festa | event_form | ["market"] | ["other"] | — |
| [2b99b22e](https://tokyotaiwanradar.com/ja/events/2b99b22e-098a-4ca3-be26-4aaf510aa041) | asahiculture | name_en | Authentic Martial Arts: Introduction to Zhengzhuan Baji Quan | Authentic Bajiquan Introductory Class: Learn True Martial A… | 0.38 |
| [337fe991](https://tokyotaiwanradar.com/ja/events/337fe991-ceeb-445c-9005-c4052b30df73) | eslite_spectrum | name_en | Limited Venue Event: Commemorating the Publication of 'Expl… | Limited Venue Event: Commemorative Talk for 'Exploring Taiw… | 0.69 |
| [b04dcb24](https://tokyotaiwanradar.com/ja/events/b04dcb24-75ee-46c5-a5d9-2e9194349d48) | ndl_opensearch | name_en | [New Release][Periodical Article]China's Economic Experimen… | China's Economic Experiment on Hainan Island as a Prelude t… | 0.83 |
| [0541fe7d](https://tokyotaiwanradar.com/ja/events/0541fe7d-cdd5-4ebc-ac8f-c992bd67c6be) | ndl_opensearch | name_en | [New Release][Periodical Article]Ashida Amendment and Civil… | Ashida Revision and Civilian Clause [Nishi Shu's 'Taiwan Co… | 0.67 |
| [3bf62e7c](https://tokyotaiwanradar.com/ja/events/3bf62e7c-8cec-4920-87b5-bb5ea582246d) | ndl_opensearch | name_en | [New Release][Periodical Article]U.S. Military Bases and Wa… | U.S. Military Bases and Wartime Access Rights: Taiwan Crisi… | 0.84 |
| [da89918f](https://tokyotaiwanradar.com/ja/events/da89918f-6afe-423a-9e4f-6ab6d1e6947d) | ndl_opensearch | name_en | [New Release][Periodical Article]In a Turbulent Era, Comple… | In a Turbulent Era, Complex Feelings… What the Japanese Lan… | 0.79 |
| [dedf08cc](https://tokyotaiwanradar.com/ja/events/dedf08cc-5184-42b1-ac7f-eafeaa9f1e30) | ndl_opensearch | name_en | [New Release][Periodical Article]Taiwan Facing Isolation an… | Taiwan Facing Isolation and Division: What Can Japanese Peo… | 0.83 |
| [a504ce93](https://tokyotaiwanradar.com/ja/events/a504ce93-9973-4fcc-9956-d3a6f4dd2278) | ndl_opensearch | name_en | [New Release]D10: Earth Walk Guide Taiwan 2027-2028 | D10: The Earth Walks Guide Taiwan 2027-2028 | 0.82 |
| [b05bf122](https://tokyotaiwanradar.com/ja/events/b05bf122-776b-43be-9862-6e2e52c084f7) | ndl_opensearch | name_en | [New Release][Periodical Article]Taiwan Startups Expanding … | Taiwan Startups Expanding into Japan: Support from Taiwan-J… | 0.78 |
| [f224887b](https://tokyotaiwanradar.com/ja/events/f224887b-fbcf-4c6c-9d0a-933cab178ba7) | note_creators | name_en | Taiwan's Kentucky Fried Chicken Has a Black Egg Tart!? | Kentucky in Taiwan Has a Black Egg Tart!? | 0.72 |
| [73cc59f0](https://tokyotaiwanradar.com/ja/events/73cc59f0-c4f6-4fcd-85a0-09292c82ee10) | peatix | name_en | 2/10 (Wed) Commemorative Lecture Series for the Publication… | 2/10 (Wed) Publication Commemoration of 'Marketing Thinking… | 0.25 |
| [fd834f08](https://tokyotaiwanradar.com/ja/events/fd834f08-659e-4bc1-b5de-8a9ed18d0e1e) | rti_jp | name_en | Naruwan Hour (Monday) - Huh, Why Are There So Many Taiwanes… | Naruwan Hour (Monday) - Huh, why are there so many Taiwanes… | 0.85 |
| [06ce84f5](https://tokyotaiwanradar.com/ja/events/06ce84f5-d25f-4c8d-b75d-cf444b2553ea) | tsutaya_portal | name_en | 【Fair】Mr. Zheng's Daily Wear and Life in Taiwan | 【Fair】Mr. Jen's Everyday Wear and Life in Taiwan | 0.85 |
| [d166962e](https://tokyotaiwanradar.com/ja/events/d166962e-e00b-49bc-b853-1aca1b3747d3) | wuext_waseda | name_en | Modern Japan's Security | Contemporary Japan's Security | 0.74 |
| [3dc1b979](https://tokyotaiwanradar.com/ja/events/3dc1b979-492d-4b04-b94e-a864d21de79c) | gguide_tv | name_zh | 特蕾莎·腾 愛歌姬的人們 第20集「唱片出道」（共48集） | 鄧麗君：愛她的人們 第20集「唱片出道」（共48集） | 0.76 |
| [cb9e4789](https://tokyotaiwanradar.com/ja/events/cb9e4789-575e-4870-abc8-ba60d1a55836) | gguide_tv | name_zh | 花よりおじいさん 第一季 法國・台灣篇＃4 | 花比花更美的爺爺 第一季 法國・台灣篇＃4 | 0.61 |
| [f960e6ed](https://tokyotaiwanradar.com/ja/events/f960e6ed-4bb6-420d-8c63-c5568eecd8bc) | gguide_tv | name_zh | 特蕾莎·邓（Teresa Teng）愛歌姬的人們 第37集「我所希望的生活」（共48集） | 特蕾莎·腾：爱歌姬的人们 第37集「我所希望的生活」（全48集） | 0.70 |
| [f6e1c088](https://tokyotaiwanradar.com/ja/events/f6e1c088-c0aa-4023-911f-31cedd3a4a62) | iwafu | name_zh | 橫濱爵士漫遊 2026 | 橫濱爵士散步道 2026 | 0.76 |
| [b04dcb24](https://tokyotaiwanradar.com/ja/events/b04dcb24-75ee-46c5-a5d9-2e9194349d48) | ndl_opensearch | name_zh | [新刊出版][期刊專文]中國・海南島的經濟實驗是台灣併合的鋪路石 | 中國・海南島的經濟實驗是台灣併合的鋪路石 | 0.83 |
| [0541fe7d](https://tokyotaiwanradar.com/ja/events/0541fe7d-cdd5-4ebc-ac8f-c992bd67c6be) | ndl_opensearch | name_zh | [新刊出版][期刊專文]芦田修正與文民條款[西修著《台灣有事與憲法修正》] | 芦田修正與文民條款[西修著《台灣有事與憲法改正》] | 0.80 |
| [3bf62e7c](https://tokyotaiwanradar.com/ja/events/3bf62e7c-8cec-4920-87b5-bb5ea582246d) | ndl_opensearch | name_zh | [新刊出版][期刊專文]美軍基地與戰時通行權：台灣危機與日澳基地 | 美軍基地與戰時進入權：台灣危機與日澳基地 | 0.74 |
| [da89918f](https://tokyotaiwanradar.com/ja/events/da89918f-6afe-423a-9e4f-6ab6d1e6947d) | ndl_opensearch | name_zh | [新刊出版][期刊專文]動盪的時代，複雜的心情… 日本語世代想要傳達的事 | 動盪的時代，複雜的心情… 日本語世代想要傳達的事情 | 0.82 |
| [dedf08cc](https://tokyotaiwanradar.com/ja/events/dedf08cc-5184-42b1-ac7f-eafeaa9f1e30) | ndl_opensearch | name_zh | [新刊出版][期刊專文]面對孤立與分斷的台灣 日本人能做的「報恩」是什麼 | 面對孤立與分斷的台灣 日本人能做的「報恩」是什麼 | 0.84 |
| [ab964e18](https://tokyotaiwanradar.com/ja/events/ab964e18-a3e3-467d-8426-b7012648f8d9) | ndl_opensearch | name_zh | [新刊出版][期刊專文]台中市立美術館館長頼依欣：對話與參與開啟的新時代美術館 - 連結在野與制度的未來策展 | 頼依欣（台中市立美術館館長）：對話與參與開啟的新時代美術館 - 連結在野與制度的未來策展 | 0.83 |
| [96021b3f](https://tokyotaiwanradar.com/ja/events/96021b3f-2b13-4d87-a442-1644df8a1f5b) | ndl_opensearch | name_zh | [新刊出版][期刊專文]來自台灣的Adoretus Dejean屬兩個新物種（鞘翅目，金龜子科，Rutelinae） | 來自台灣的Adoretus Dejean, 1833（鞘翅目，金龜子科，Rutelinae）兩個新物種 | 0.75 |
| [9efb3a60](https://tokyotaiwanradar.com/ja/events/9efb3a60-89ef-43c4-8b9f-ca59af9fef2f) | note_creators | name_zh | 台灣鐵道在富士見野 | 台灣鐵道在藤見野 | 0.82 |
| [93c5287a](https://tokyotaiwanradar.com/ja/events/93c5287a-31bb-49a4-8b2b-543c9bc48d05) | peatix | name_zh | 5月16日（星期六）舉行【會場限定】《台灣、甜點之旅》出版紀念 池澤春菜女士講座活動 | 5月16日（星期六）舉行【會場限定】《台灣、お菓子の旅》刊行紀念 池澤春菜女士講座活動 | 0.84 |
| [2d14286b](https://tokyotaiwanradar.com/ja/events/2d14286b-973d-4cbc-ba2d-a4c187332e0c) | tokyoartbeat | name_zh | 人人皆可AI：重新思考亞洲的社會與藝術 | 人人皆可的人工智慧：重新思考亞洲的社會與藝術 | 0.82 |


# V2.0 官方網站自動巡檢

前置已完成：公開站瀏覽器驗收通過。2026-12-31接續實作只讀巡檢首版，第一階段範圍為6份已直接核對的主要升學官方來源，不表示全站710筆皆已自動巡檢。

## 第一階段

從原版 539 筆有連結資料中抽取 53 個不同來源網址；各來源保留所關聯的原始記錄 ID。區分主辦單位、教育機關、公文轉知、第三方彙整與待分類來源；不以網域後綴自動認定官方。

先做每日低頻連線與內容快照，記錄 UTC／臺灣時間、HTTP 狀態、重新導向、內容雜湊、錯誤與前次差異。限制並發、逾時與重試，遵循各站 robots 與使用限制。不繞過登入、驗證碼或防爬限制。

## 人工核定

巡檢只產生「內容變動待複核」候選，不自動新增活動，不自動改日期、來源可信度或倒數資格。審查需記錄公告標題、主辦單位、年度、原始 URL、原文引用位置、日期及精確時刻、查核者與查核時間。

採獨立驗證層保存修訂與原始事件的對照；原始 710 筆與 V1.7.3 基準不變。PDF 需區分實際文字與 OCR，首頁變動不視為活動異動。

## 執行與交付

優先採本 Repository 的排程 CI 或既有免費環境，需確認服務當時額度；需要新授權或付費先詢問使用者。產出來源清單、巡檢腳本、無網路測試 fixtures、差異報告與人工審查佇列。不得把連線成功說成日期查核完成。

## 首版實作與實測

scripts/monitor_official.py使用Python標準函式庫，來源直接讀src/verified-dates.json的6份正式來源。先查robots.txt，不允許／無法確認時跳過；只處理已登錄HTTPS來源與重新導向，限制18秒、8MB、低頻串行。HTML忽略script/style後正規化文字；PDF比對檔案指紋。不轉載公告全文，不自動新增或更改事件。

執行npm run patrol，結果在work/monitor-report.json及.md。相對_ref/monitor-baseline.json的已保存內容指紋比較；這是相對保存基準的差異，不宣稱相對昨天或正式日期異動。確認內容後可人工執行--save-baseline，僅更新內容指紋，不授予正式日期資格。

首次實測見monitor-first-run.json：大考中心、分發委員會、技專測驗中心3份取得HTTP200並建立指紋；會考及甄選會繁星／申請共3份因robots規則跳過並標示需要人工複核，未繞過限制。

5個無網路測試檢查可見日期異動、腳本雜訊排除、失敗不當作未變動、基準不被巡檢自動更改、空白／偽PDF與非登錄重新導向。

排程設定檔為_ref/github-official-patrol.yml（待授權後放入.github/workflows/official-patrol.yml）：每天UTC23:17（臺灣翌日07:17），另可手動執行。只使用public repository的標準ubuntu-latest、contents:read，不建立付費runner、cache或artifact。結果留在Actions工作摘要與日誌。排程是否已啟用及首次雲端結果需以實際Actions執行紀錄為準。GitHub排程可能延遲，公開repo久無活動可能暫停，並非具到點保證的監控服務。

官方費用與排程規則查核：
- https://docs.github.com/en/actions/concepts/billing-and-usage
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows

## 第二階段：觀察清單擴充（2026-12-31）

巡檢來源原本只讀`src/verified-dates.json`，等於「要先核定日期才能被巡檢」，造成雞生蛋問題。
新增`src/patrol-sources.json`的`watch`觀察清單與之脫鉤：清單內的網址只做內容指紋比對，
**不授予任何官方日期資格、不列入倒數、不改動事件**；報告新增「日期已核定」欄位區分兩者，
測試`test_watch_list_is_official_only_and_never_grants_date_status`強制觀察清單
必須通過連結政策、不得與已核定來源重名、不得被任何紀錄當作查核來源。

目前21份觀察來源涵蓋英語檢定、第二外語檢定、自然科學競賽、程式及科技競賽、數學競賽、
語文及閱讀競賽、多元及國際競賽與桃園／宜蘭資優公告，合計約440筆相關紀錄。
依「首頁變動不視為活動異動」原則，純首頁與登入頁一律不納入。

兩份來源對本巡檢User-Agent回應HTTP 403，依不繞過防爬限制的規定移出清單、改列`manualOnly`：
歌德學院TestDaF考期（12筆）與VEX IQ賽期（3筆），一律人工查核。

2026-12-31本機實測28份來源：3份`unchanged`、21份`first-observation`建立首次指紋、
3份`robots-disallowed`、1份`fetch-error`（www.tyc.edu.tw逾時，同日前一次為HTTP 200，判為暫時性）。
已人工確認後執行`--save-baseline`，保存24份內容指紋。

後續才擴充其餘官方來源，建立更精確的公告區塊與日期候選人工審核介面。

## 排程授權狀態

2026-12-31首次發布時，GitHub拒絕OAuth App新增workflow，理由為現有scope缺少workflow。未擴大CLI權限，改由使用者於GitHub網頁直接建立`.github/workflows/official-patrol.yml`（commit 122a3fe），內容與`_ref/github-official-patrol.yml`相同。

**排程已啟用。** 同日手動觸發run 52931672457於ubuntu-latest成功，耗時25秒：離線測試5項通過，6份來源中大考中心、分發委員會、技專測驗中心取得HTTP200且相對保存基準`unchanged`；會考、甄選會繁星／申請3份維持`robots-disallowed`並標示需人工複核，雲端與本機結果一致。未自動新增或更改任何事件、日期與倒數資格。

後續排程為每天UTC23:17（臺灣翌日07:17）。GitHub排程可能延遲，公開repository久無活動時可能自動停用，須以實際Actions紀錄為準，不視為具到點保證的監控服務。

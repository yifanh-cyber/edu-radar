# EDU RADAR V1.7.5 驗收報告

日期：2026-12-31，Asia/Taipei。**V1.7.5 公開測試站部署及電腦／手機尺寸瀏覽器驗收通過。**

- 公開站：https://yifanh-cyber.github.io/edu-radar/
- 獨立 Repository：https://github.com/yifanh-cyber/edu-radar
- 成功部署紀錄：https://github.com/yifanh-cyber/edu-radar/actions/runs/52881669947
- 部署程式版本：`aa754e611ecd77acb1464818caeb3672cdfeb7ff`
- 機器可讀證據：`live-verification.json`、`browser-verification.json`、`data-integrity.json`

## 已通過

| 項目 | 證據 |
|---|---|
| 原始備份 | SHA-256 與使用者下載原檔一致 |
| 710 筆、13 分類保留 | 完整性測試逐字比對 710 個 article 全部相同 |
| 日期與可信度 | 5 組 Node 測試通過；涵蓋跨臺灣午夜、閏日、非法日期、未確認不倒數 |
| 電腦 Chrome 本機頁面 | TODAY 顯示當日 2 筆；搜尋／分類篩選、跨年切月至 2027-01、點選 01-11 顯示 6 筆 |
| 日期待複核 | 學測與分科維持待複核，展開後未顯示正式倒數 |
| 瀏覽器追蹤 | 加入 TOI 事件，重整頁面後仍保留 |
| 手機尺寸 | 內建瀏覽器 390×844、375×812，文件寬度未超出可視區域 |
| 手機操作 | 主選單、跨年月曆、01-11 詳情、搜尋無結果、時間軸載入更多與 206 筆無日期紀錄 |
| JavaScript | 上述本機操作未記錄到 console error |
| 獨立 Repository | https://github.com/yifanh-cyber/edu-radar 已建立 |

## 部署後驗收

以下全部使用公開 HTTPS 網址操作，並非僅檢查本機或部署設定。

| 項目 | 結果 |
|---|---|
| 電腦 Chrome | viewport 寬 1470，文件與可視內容寬皆 1455，無水平溢出 |
| 公開資料 | DOM 710 筆 article、分類選單 13 類；下載的公開 HTML 與測試建置及原始資料比對 |
| TODAY | 2026-12-31 顯示 2 筆今日事件、7 天內 2 筆報名截止 |
| 月曆 | 2026-12 跨年至 2027-01，點選 01-11 顯示正確 6 筆 |
| 篩選 | 國小資優＋桃園 13 筆；不存在字詞 0 筆並顯示空結果提示 |
| 時間軸 | 初始 15 日期群組，載入更多變為 30；無確切日期篩選保留 206 筆 |
| 截止提醒 | 7 天範圍顯示 2 筆，30／90 天及所有未來日期可切換 |
| 待複核不倒數 | 學測與分科共 2 筆待複核升學考試，待複核卡片倒數元素為 0 |
| 追蹤保存 | 電腦及手機尺寸瀏覽器皆完成加入後重整仍保留 1 筆 |
| 手機 390×844 | 可視內容寬與文件寬皆 375，月曆、截止與追蹤保存通過 |
| 手機 375×812 | 可視內容寬與文件寬皆 360，國際升學篩選顯示 1 筆 |
| JavaScript 錯誤 | 電腦與手機尺寸的上述操作 console error 均為 0 |
| 文件與版本 | README、AGENTS、資料結構、開發紀錄、版本紀錄、Claude Code 交接均位於獨立 Repository；原始版本 v1.7.3 與交付版本 v1.7.5 以 Git tag 保存 |

瀏覽器尺寸含捲軸時，可視內容寬略小於 viewport；判斷水平溢出採 document.scrollWidth 與 document.clientWidth 比較。

## 範圍限制

手機為瀏覽器尺寸驗收，尚未進行真實 iPhone Safari 或 Android Chrome 實機測試。未逐筆重新查核官方公告、未完成所有來源連線與報名期間配對。正式倒數沿用原有官方標記，並清楚揭露此界線；本次未新增日期或官方公告。

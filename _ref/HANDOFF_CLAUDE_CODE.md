# Claude Code 交接

## 先讀

`README.md` → `AGENTS.md` → `DATA_STRUCTURE.md` → `ACCEPTANCE.md` → `V2_PLAN.md`。

## 專案邊界

只使用獨立 Repository `https://github.com/yifanh-cyber/edu-radar`。此專案不是 Downloads 底下其他專案的一部分。不要在 Downloads 或其他既有儲存庫根目錄執行 add、commit 或 push。

## 架構

- 原版：`_ref/baseline/EDU_RADAR_V1.7.3.html`，不可改寫。
- `src/shell.html`：新增檢視的 HTML 外框。
- `src/legacy-controls.html`、`src/legacy-notes.html`：原版篩選與歷次查核說明。
- `src/styles.css`：電腦側欄、手機底部導覽與各檢視排版。
- `src/core.js`：可在 Node 執行的日期、可信度與事件分類函式。
- `src/app.js`：讀取投影後的 cards，統一篩選並渲染各檢視。
- `scripts/build.py`：組裝獨立 HTML。以不可修改基準建立710筆穩定ID投影，透過projection.py套用官方日期及連結政策。
- `public/`：Netlify 發布目錄；`docs/`：GitHub Pages 發布目錄。
- `EDU_RADAR_V1.7.6.html`：可離線開啟的單檔版。

## 修改與驗證

```sh
npm run build
npm test
npm start
```

瀏覽器需重整以載入新建置。覆蓋手機 375／390 寬與電腦畫面；驗證五個主檢視、空結果、篩選交集、跨年切月、方向鍵選日、追蹤重整保存與待複核不倒數。不能把尺寸模擬說成 iPhone／Android 實機測試。

## 已知界線

本次沒有重新逐筆核對 53 個不同來源、沒有完整費用／考區建檔、沒有完整報名起訖配對，也沒有對活動期間展開每日事件。當日截止不判斷精確時分；已提供原始日期與備註供查核。追蹤僅存於本機，沒有跨裝置帳戶或推播。

34筆升學時程已由官方簡章核對，來源在src/verified-dates.json；其餘依原版狀態，HTTP200不能認定日期正確。

## 下一步

V1.7.5 公開部署與實際驗收結果以 `ACCEPTANCE.md` 為準。通過後才進 V2.0 的官方來源巡檢；先建立可審查的快照與差異，不直接改正式日期。任何新增帳號授權或費用先通知使用者。

## 最新內容維護

公開頁不得顯示版號。分類與縣市採方塊；來源／可信度篩選已移除。月曆格直接印出所有事件名稱，手機內部橫滑。

每日信念按明確日期排到2027年底，不允許取餘數循環；新增文字需核對原作，摘意不能冒充逐字名言。先讀DAILY_CONTENT.md。單檔、public/index.html與docs/index.html必須同次build且相同。最新公開驗收見ACCEPTANCE.md與browser-verification-v1.7.6.json。

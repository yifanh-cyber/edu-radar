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
- `src/app.js`：讀取原始 cards，統一篩選並渲染各檢視。
- `scripts/build.py`：組裝獨立 HTML。保留原始 710 個 article，沒有重寫資料庫。
- `public/`：Netlify 發布目錄；`docs/`：GitHub Pages 發布目錄。
- `EDU_RADAR_V1.7.5.html`：可離線開啟的單檔版。

## 修改與驗證

```sh
npm run build
npm test
npm start
```

瀏覽器需重整以載入新建置。覆蓋手機 375／390 寬與電腦畫面；驗證五個主檢視、空結果、篩選交集、跨年切月、方向鍵選日、追蹤重整保存與待複核不倒數。不能把尺寸模擬說成 iPhone／Android 實機測試。

## 已知界線

本次沒有重新逐筆核對 53 個不同來源、沒有完整費用／考區建檔、沒有完整報名起訖配對，也沒有對活動期間展開每日事件。當日截止不判斷精確時分；已提供原始日期與備註供查核。追蹤僅存於本機，沒有跨裝置帳戶或推播。

來源與權威性依原版，不能僅憑 HTTP 200 就自動認定公告或日期正確。學測、分科等原版待複核升學日期維持待複核。

## 下一步

V1.7.5 公開部署與實際驗收結果以 `ACCEPTANCE.md` 為準。通過後才進 V2.0 的官方來源巡檢；先建立可審查的快照與差異，不直接改正式日期。任何新增帳號授權或費用先通知使用者。

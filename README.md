> 最新修訂 V1.7.6：366則按日期排定的每日信念、臺灣時鐘、重要節日、完整文字月曆、34筆官方時程查核。公開介面與分頁標題不顯示開發版號。

# EDU RADAR 教育雷達

延續使用者提供的 **EDU_RADAR_V1.7.3.html**，完整保留 **710 筆紀錄、13 大情報分類**。V1.7.4 整合情報工作台，V1.7.5 為本次瀏覽器驗收與公開測試版本。

- Repository：[yifanh-cyber/edu-radar](https://github.com/yifanh-cyber/edu-radar)
- 公開測試站：[EDU RADAR V1.7.6](https://yifanh-cyber.github.io/edu-radar/)（已完成部署後瀏覽器驗收，詳見 `_ref/ACCEPTANCE.md`）
- 原始備份：`_ref/baseline/EDU_RADAR_V1.7.3.html`
- 單檔離線版：`EDU_RADAR_V1.7.6.html`，可直接用瀏覽器開啟。

## 功能

- TODAY：今日事件、7 天內報名截止、日期事件與無日期紀錄統計。
- 互動月曆：跨年月切換、當日事件清單、官方／待複核色點、方向鍵選日。
- 時間軸：依開始日排序、分批載入、無日期紀錄完整保留。
- 截止與倒數：7／30／90 天及全部未來報名截止、考試倒數、待複核升學考試另列。
- 全站共用篩選：搜尋、13 分類方塊、22 縣市方塊及時間按鈕；不使用下拉選單。
- 每日信念：2026-12-31至2027-12-31每天不同，12則短摘句及354則明確標示的觀點摘意；詳見 `_ref/DAILY_CONTENT.md`。
- 右上角臺灣時鐘與重要節日。
- 我的追蹤：使用 localStorage，僅在這個瀏覽器提供站內追蹤，不含背景推播。
- 手機底部導覽、電腦側欄；無外部字型、執行時套件或第三方追蹤碼。

## 本機開發

需要 Python 3 與 Node.js（建議 22 以上），不必安裝 npm 套件。

```sh
npm run build
npm test
npm start
```

開啟 `http://127.0.0.1:8175`。修改 `src/` 後重新 build，並重新整理頁面。

`scripts/build.py` 以原版710筆為基礎，透過 `projection.py` 套用可追溯的官方查核與連結政策，原始HTML完整保留於不可修改的備份。輸出 `public/index.html`（Netlify）、`docs/index.html`（GitHub Pages）與單檔版，三者相同。

## 資料與倒數原則

V1.7.6 已直接核對34筆升學時程，標為「官方已查證」並記錄官方來源及查核日。其餘官方標記沿用 V1.7.3，**不表示本版已重新逐筆驗證全站公告**。正式倒數須同時具備：官方旗標、`官方來源有日期` 或 `官方已查證` 狀態、有效完整日期及 http(s) 來源連結。未確認日期不提供倒數，不依歷年慣例推算日期。

以 `Asia/Taipei` 計算日曆日差；截止當日不表示仍可報名，精確時間一律依原始簡章。月曆與時間軸顯示開始日，不推算未結構化的結束日。無日期追蹤入口不代表已確認開辦。

## 部署

GitHub Pages：Repository → Settings → Pages → Deploy from a branch → `main` → `/docs` → Save。只發布 `docs/`，開發與交接文件放 `_ref/`。

Netlify 備用：使用 `netlify.toml`，Publish directory 為 `public`。新增帳號授權、付費方案或額外服務前，先取得使用者同意。

## 協作與交接

請先讀 `AGENTS.md`、`_ref/HANDOFF_CLAUDE_CODE.md`、`_ref/DATA_STRUCTURE.md` 與 `_ref/ACCEPTANCE.md`。不可刪除或改寫原始備份；資料變更必須具備來源與可追溯紀錄。

民間整理／商業網站不放前台連結，唯一可接受的商業例外為逗點教室；目前未新增未確認的逗點網址。V2.0 只讀巡檢可執行 `npm run patrol`，涵蓋 7 份已核定日期的來源與 `src/patrol-sources.json` 的 21 份觀察來源。觀察來源**只比對內容指紋，不授予官方日期資格、不列入倒數**；報告以「日期已核定」欄位區分。對巡檢 User-Agent 回應 403 的來源一律移出清單改為人工查核，不繞過防爬限制。每日排程已啟用（`.github/workflows/official-patrol.yml`，臺灣時間每日07:17，另可手動觸發）。巡檢只產生待人工複核的差異，不會自動更改事件、日期或倒數資格。詳見 `_ref/V2_PLAN.md`。

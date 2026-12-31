# 開發紀錄 — 2026-12-31

1. 起始工作資料夾為空；從原對話確認 V1.7.3 的來源與交接需求。
2. 使用者下載原始 HTML 後，讀取完整檔案，核對 710 筆與 13 分類，建立不可改寫的基準備份與 Git 標籤。
3. 直接保留原始 article，擴充 TODAY、互動月曆、時間軸、截止提醒、考試倒數與瀏覽器追蹤。
4. 使用獨立 Git 儲存庫，建立 GitHub `yifanh-cyber/edu-radar`，沒有操作其他專案的版本紀錄。
5. 以 Node 原生測試與 Python 完整性檢查驗證資料與倒數規則；以真實瀏覽器操作本機頁面，手機採尺寸模擬。
6. 受限網路環境中的 `gh auth status` 曾回報登入失敗；在允許網路的環境確認原有 keyring 登入有效。沿用既有 GitHub 瀏覽器、連接器與 CLI 授權，不新增 token。連接器上傳的檔案逐一驗證 Git blob 雜湊。
7. GitHub Pages 設定 `main /docs`，建置作業 52881669947 成功。實際開啟公開站，完成電腦 Chrome 與手機 375／390 尺寸驗收。最終證據寫入 `ACCEPTANCE.md` 與 `live-verification.json`。
8. 本機與 GitHub main 版本紀錄已同步；初始本機匯入歷史另保留於 local-import-snapshot 分支，正式 main 以遠端同一條可追溯歷史接續。

沒有新增官方公告、捏造日期、將待確認日期升級為正式倒數或購買服務。

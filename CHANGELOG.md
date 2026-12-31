## 1.02 - 2026-12-31

### 修正
- 改用 PyInstaller onedir 模式打包，修正啟動時出現「Could not create temporary directory!」導致無法開啟程式的問題。
- Release 壓縮檔改為包含 `game_launcher_v1.02.exe` 與必要 `_internal/` 元件，完整解壓後即可執行。

## 1.01 - 2026-12-31

### 新功能
- 新增集中管理的版本資訊，目前版本為 v1.01。
- 打包執行檔與 Release 壓縮檔名稱加入版本號（`game_launcher_v1.01.exe`、`game_launcher_v1.01.zip`）。
- 編輯遊戲資料時，SteamGridDB 搜尋框若為空，會自動填入英文名稱後再開啟搜尋。

### 修正
- Steam 搜尋改為精確比對遊戲標題，避免查無遊戲時誤用無關的商店網址與封面圖。
- 修正查詢字串包含 `&` 等特殊字元時的 URL 編碼問題。
- 統一視窗標題、工具列版號與 Windows 檔案版本資訊。

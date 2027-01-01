## 1.12 - 2026-12-31

### 新功能
- 更換應用程式圖示為 Game Boy Advance 圖示，套用於視窗圖示與打包後的 exe 圖示。
- 新增多尺寸 `assets/icon.ico`（16～256px）與 `assets/icon.png`（256×256）。

## 1.11 - 2026-12-31

### 修正
- 新增 Windows 完整性層級檢查（`get_integrity_level`）；若執行檔或資料夾被標記為 Low Integrity，會提示以 `icacls` 還原為 Medium。
- 修正 `game_launcher` 資料夾與執行檔的完整性標籤為 Medium，避免子行程 Chrome 無法寫入設定檔而無法開啟視窗。
- 啟動 log 加入 `integrity=...` 資訊，方便區分沙箱與檔案權限問題。

## 1.10 - 2026-12-31

### 修正
- `webbrowser.open()` 成功開啟 Chrome 分頁後，主動將 Chrome／Edge／Brave／Firefox 的可見視窗還原並帶到最前景，修正新分頁被最大化的啟動器視窗遮住的問題。
- 新增前景視窗偵測與 `bring browser to foreground` 日誌紀錄。

## 1.09 - 2026-12-31

### 修正
- 還原 v1.0 的瀏覽器開啟方式：優先使用 `webbrowser.open()`（Windows ShellExecute），因為在 PyInstaller onedir 冷凍程式中直接 `Popen` Chrome 會使 Chrome 以 `0x80000003` 結束。
- 只有在預設瀏覽器開啟失敗時，才依序退回直接啟動已安裝瀏覽器、`os.startfile`、`cmd start` 與 `explorer.exe`。
- 受限沙箱環境（`DSH_SESSION_ID`）下不再嘗試啟動外部瀏覽器，避免誤報成功。

## 1.08 - 2026-12-31

### 修正
- 啟動時偵測是否由 DeepSeek Harness 等受限沙箱環境執行；若是，顯示明確的啟動方式提醒（按 Win + R 貼上路徑重新啟動），並將啟動環境寫入 `browser_open.log`。
- 新增 `is_restricted_launch` 判斷與測試。

## 1.07 - 2026-12-31

### 修正
- Chrome／Edge／Brave 改用獨立設定目錄（`%LOCALAPPDATA%\\game_launcher_browser`）啟動，強制建立全新的可見視窗，不再把網址交給可能沒有視窗的既有 Chrome 行程。
- 啟動參數加入 `--no-first-run` 與 `--no-default-browser-check`，避免首次啟動提示阻擋開啟。
- 直接啟動的瀏覽器若立即異常結束（例如在沙箱環境中被 crashpad 拒絕），改透過 `WScript.Shell` COM 在沙箱外開啟網址。

## 1.06 - 2026-12-31

### 修正
- 修正瀏覽器候選順序：先嘗試所有安裝目錄中的 Chrome，再嘗試 Edge／Brave／Firefox，避免 `Program Files (x86)` 的 Edge 搶先於 `Program Files` 的 Chrome 被啟動。
- 依 `browser_open.log` 實測，先前實際啟動的是沒有顯示視窗的 Edge；現在會優先啟動 Chrome 並以 `--new-window` 開新視窗。

## 1.05 - 2026-12-31

### 修正
- 開啟外部連結時改用 `--new-window`（Firefox 為 `-new-window`）強制建立新視窗，避免 Chrome／Edge 把網址開在背景或未顯示的既有視窗。
- 新增 `cmd start` 與 `explorer.exe` 備援，並將每次開啟嘗試寫入執行檔同目錄的 `browser_open.log` 以便追查。

## 1.04 - 2026-12-31

### 修正
- 修正瀏覽器開啟順序：優先直接啟動已安裝的 Chrome／Edge 等瀏覽器，再退回系統預設關聯，避免 `webbrowser.open()` 回傳成功卻未實際開啟視窗。
- 主畫面「Steam 商店」、影片連結與 SteamGridDB 搜尋備援皆使用新的開啟流程。

## 1.03 - 2026-12-31

### 修正
- 主畫面的「Steam 商店」、影片連結與 SteamGridDB 搜尋改用具備備援的瀏覽器開啟流程；系統預設開啟失敗時，會改以已安裝的 Chrome、Edge 等瀏覽器開啟。
- 強化 Steam 精確比對回歸測試，確認 `Cheat Engine` 不會被誤配為 `Infestation: The New Z`。
- 清理本機遊戲資料中被舊版誤抓的 Steam 連結、封面與簡介（`Cheat Engine`、`Shining Force II`）。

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

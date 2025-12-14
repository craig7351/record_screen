# Python Screen Recorder

一個簡單且功能強大的 Python 螢幕錄影工具。
提供區域錄影、全螢幕錄影，並支援 4K 高解析度螢幕。

## ✨ 功能特色

*   **多種錄影模式**：
    *   **Region Mode (區域模式)**：透過可調整綠色視窗，精準選擇錄影範圍。支援即時座標顯示 (X, Y, W, H)。
    *   **Full Screen (全螢幕模式)**：一鍵鎖定整個螢幕進行錄製，包含工具列與視窗邊框。
*   **高解析度支援**：自動偵測並適應 4K/High DPI 螢幕，錄製範圍不跑位。
*   **直覺介面**：簡單的開始/停止按鈕，錄影結束後自動跳出存檔對話框。
*   **輕量化高效能**：基於 `mss` (截圖) 與 `opencv` (寫入)，資源佔用低。

## 🚀 快速開始

### 方式一：直接執行 (Windows)
點擊專案目錄下的 `start.bat` 即可自動設定環境並啟動程式。

### 方式二：手動執行
1.  安裝依賴：
    ```bash
    pip install -r requirements.txt
    ```
2.  執行程式：
    ```bash
    python main.py
    ```

## 🎮 操作說明

1.  **選擇模式**：
    *   預設為 **Region Mode**，拖曳「綠色視窗」至您想錄製的區域。
    *   若需全螢幕，點擊橘色的 **Full Screen** 按鈕。
2.  **開始錄影**：點擊 **Start Recording**。
    *   Region Mode 下，綠色視窗會隱藏。
    *   Full Screen Mode 下，將錄製所有畫面。
3.  **停止錄影**：點擊 **Stop**。
4.  **存檔**：選擇儲存路徑 (MP4 格式)。

## 🛠️ 開發與建置

### GitHub Actions 自動打包
本專案已設定 GitHub Actions。當您 Push 代碼至 GitHub 時，系統會自動透過 PyInstaller 打包成 `.exe` 執行檔，並可在 Actions 頁面的 "Artifacts" 下載。

### 本地打包 (選用)
若需在本地打包 EXE：
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "ScreenRecorder" main.py
```

## 技術堆疊
*   Python 3.x
*   Tkinter (GUI)
*   MSS (Screen Capture)
*   OpenCV (Video Encoding)

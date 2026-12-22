# 在 Apple Silicon Mac 上用 Wine 執行《棕色塵埃 2》PC 版

記錄如何用 Wine（讓 Windows 程式在其他系統上執行的開源相容軟體）在 Mac 上執行官方 PC 版，包含安裝腳本、遇到的問題和解法。

> [!WARNING]
> **使用前請先看：帳號可能受到限制，風險由你自行承擔。**
>
> - 這是玩家自製的非官方專案，和 NEOWIZ、Gamfs 無關，也**沒有獲得他們的授權、認可或支援**。
> - 官方客服**不建議**使用任何非官方提供的程式，並表示因此造成的帳號限制由玩家自行承擔。
> - 不能接受帳號被限制，就不要使用。詳見[服務條款與帳號風險](#服務條款與帳號風險)。

**這個專案做什麼、不做什麼**

| 會做 | 不會做 |
|---|---|
| 建立獨立的 Wine 環境，並修正 Wine 的相容問題 | 修改遊戲檔案、遊戲數值或連線資料 |
| 複製你自己從官方取得的 PC 版 | 提供遊戲檔案或下載點 |
| 啟動遊戲，登入由你在遊戲內完成 | 收集或傳送帳號密碼 |
| | 提供外掛、巨集、自動點擊，或繞過任何保護機制 |

**測試狀態**：2026-12-22 在一台 M1 Pro 上完成安裝、登入並進入遊戲。其他機型和版本還沒測過，不保證能用。

**English**: Unofficial, player-made notes and scripts for running the official Windows client of BrownDust2 on Apple Silicon Macs through Wine. Not affiliated with, authorized or endorsed by NEOWIZ or Gamfs. Official support advises against using any program they do not provide, and your account may be restricted. Use at your own risk. No game files, cheats, macros or automation are included.

## 需要準備

| 項目 | 說明 |
|---|---|
| Mac | Apple Silicon，已安裝 Rosetta 2（`softwareupdate --install-rosetta`）。測試環境為 M1 Pro、macOS 26.2 |
| 空間 | APFS 磁碟，約 25 GB |
| 指令列工具 | `xcode-select --install`，提供 `python3` 和 `codesign` |
| Wine | [`wine-stable-11.0_1-macos-x64.tar.xz`](https://github.com/Gcenx/macOS_Wine_builds/releases/tag/11.0_1)，不用解壓縮 |
| Sikarugir | 用 [Sikarugir](https://github.com/Sikarugir-App/Sikarugir) 建立一個使用 Wine 11.0 引擎的 App。這裡只取用它的 DXMT、GStreamer 和視窗驅動 |
| 遊戲 | 官方 PC 版資料夾 `BrownDust2_10000002`，內有 `BrownDust II.exe`。測試版本為 2.41.13 |

repo 不含遊戲、Wine、DXMT 或 GStreamer 的檔案。

遊戲資料夾要先由官方安裝程式產生。這次是從既有的安裝複製，**從官方安裝程式開始的流程還沒驗證**。

## 安裝

```sh
./scripts/install.sh \
  --wine ~/Downloads/wine-stable-11.0_1-macos-x64.tar.xz \
  --sikarugir "$HOME/Applications/Sikarugir/你的App.app" \
  --game /路徑/BrownDust2_10000002 \
  --dest "$HOME/Games/BD2"
```

- `--dest` 的上層資料夾要先存在，`--dest` 本身不能存在。腳本不會覆寫資料夾，也不會修改來源檔案。
- 測試機器花了 6 到 7 分鐘，大多用在第一次建立 GStreamer 快取。
- Wine 壓縮檔和要修正的檔案都會檢查 SHA-256，版本不同就停止。

## 啟動

雙擊安裝資料夾裡的 `play.command`，遊戲期間不要關閉終端機視窗。第一次登入後，遊戲會下載約 21.7 GB 的資源。

遊戲改版後，目前沒有自動更新的方法。

**裝在外接硬碟**：ExFAT 不行，可以在上面建立 APFS 映像檔再安裝進去。

```sh
hdiutil create -size 80g -type SPARSEBUNDLE -fs APFS -volname BD2 /Volumes/外接碟/BD2.sparsebundle
hdiutil attach /Volumes/外接碟/BD2.sparsebundle
```

之後每次玩之前要先掛載。拔除硬碟前，先關遊戲並退出映像檔。

## 遇到問題時

| 症狀 | 先檢查 |
|---|---|
| 登入頁空白 | 先等 30 秒。仍空白見問題 3 |
| 看得到畫面但不能點 | 有沒有其他置頂視窗蓋住。再見問題 4 |
| 下載前一直轉圈 | 見問題 6 |
| 安裝中途失敗 | 安裝資料夾裡的 `install.log` |
| 一直顯示遊戲還在執行 | 照畫面上的指令結束殘留程序 |
| 顯示空間不足 | 遊戲看的是安裝資料夾所在的磁碟 |

遊戲日誌在 `prefix/drive_c/users/<使用者>/AppData/LocalLow/Gamfs/BrownDust II/Player.log`，Wine 日誌是安裝資料夾裡的 `play.log`。兩者都可能含帳號資訊，不要直接公開。

## 問題總覽

| # | 症狀 | 原因 | 解法 | 狀態 |
|---|---|---|---|---|
| 1 | 開場白畫面，最後堆疊溢位 | Sikarugir 的 Wine 11.0 和 Unity Mono 不相容 | 改用 Gcenx Wine 11.0_1 | ✅ |
| 2 | 按登入後崩潰 | 登入元件自帶的 `vulkan-1.dll` 讓 DXVK 重複初始化 | 強制使用 Wine 內建版本 | ✅ |
| 3 | 登入視窗空白 | 網頁畫面傳不到遊戲 | 改用 DXMT，並關閉登入瀏覽器的硬體加速 | ✅ |
| 4 | 畫面正常，但完全不能點 | `winemac` 和 `wineserver` 的請求編號差 1 | 修正 7 個編號 | ✅ |
| 5 | 登入時跳錯誤視窗，擋住遊戲 | Wine 沒有實作登入瀏覽器要用的函式 | 補上函式，並隱藏錯誤視窗 | ⚠️ 登入正常，關閉登入頁時仍會崩潰 |
| 6 | 下載前一直轉圈 | 缺 GStreamer，背景影片播不了 | 補上 GStreamer | ✅ |
| 7 | 可用空間只有約 16 GB | 遊戲看的是 C 槽所在硬碟 | 把整個 Wine 環境搬到外接碟 | ✅ |
| 8 | 下載期間不斷出現 `Got null handle` | 背景影片的貼圖不能共享 | 改用一般記憶體傳送影片畫面 | ⚠️ 獨立測試通過，遊戲內未驗證 |

## 各問題細節

### 1. 開場白畫面

使用 Sikarugir 的 Wine 時，遊戲停在白畫面，最後崩潰。症狀和 [Sikarugir #289](https://github.com/Sikarugir-App/Sikarugir/issues/289) 描述的 Unity Mono 相容問題吻合。換成 Gcenx Wine 11.0_1 後就能正常啟動。根因是依症狀和該回報推論的，沒有直接量測。

### 2. 按登入後崩潰

登入頁使用 Vuplex WebView（內嵌 Chromium），它的資料夾裡有自己的 `vulkan-1.dll`。用獨立小程式對照：

| Vulkan | DXVK 初始化次數 | 結果 |
|---|---:|---|
| 元件自帶 | 26 | 堆疊溢位 |
| Wine 內建 | 1 | 正常 |

解法是在 `WINEDLLOVERRIDES` 加上 `vulkan-1=b`。

### 3. 登入視窗空白

DXVK 1.10.3 在 `IDXGIResource::GetSharedHandle` 回傳 `0x80070057`，網頁畫面傳不到遊戲。DXMT 在跨程序測試中可以正常分享。

DXMT 需要 `winemac` 提供額外介面，原版 Gcenx Wine 沒有，所以換用 Sikarugir 的 `winemac`。**這個替換造成了問題 4。**

只換 DXMT 還不夠。全新環境第一次測試時沒有關閉內嵌 Chromium 的硬體加速，登入請求成功，但卡在登入頁；關閉後重測就能登入。這是各一次的對照結果。

腳本會先寫好 `Vuplex.WebView/chromium-cache/Local State`：

```json
{"hardware_acceleration_mode":{"enabled":false}}
```

### 4. 畫面正常但不能點

遊戲收到的視窗事件是 0。比對兩版 `winemac.so` 後，發現 7 處 `wineserver` 請求的編號都剛好多 1，例如：

| 用途 | Sikarugir 送出 | Gcenx 預期 |
|---|---:|---:|
| 登記事件佇列 | `0x74` | `0x73` |
| 滑鼠事件 | `0xa5` | `0xa4` |

事件佇列因此沒有登記成功。改正後，遊戲立刻收到視窗事件，滑鼠也能點。

修正腳本：[`scripts/patch_winemac.py`](scripts/patch_winemac.py)。它會檢查 SHA-256，只接受測試過的那個檔案。

排查時走過的彎路：
- 一開始懷疑遠端桌面、系統負載和置頂視窗，都不是主因。
- 只補上 Sikarugir 的 `win32u` 不可行，會連桌面視窗都建不出來。

### 5. 登入時的錯誤視窗

```text
Unimplemented function USERENV.dll.DeriveAppContainerSidFromAppContainerName
```

崩潰的是內嵌瀏覽器，不是遊戲。[`scripts/patch_wine.py`](scripts/patch_wine.py) 會在 Wine 的 `userenv.dll` 補上這個函式，原始碼在 [`src/derive_sid.c`](src/derive_sid.c)。用 Microsoft Edge 的公開名稱測試，結果和已知的 SID 一致。

套用後重新登入成功，這個錯誤沒有再出現。但登入成功、登入頁關閉時，瀏覽器仍以另一個例外（`0x80000003`）結束，原因未查，沒看到影響遊戲。所以安裝腳本仍會關閉錯誤視窗，避免它置頂擋住遊戲：

```text
HKCU\Software\Wine\WineDbg  ShowCrashDialog = 0 (REG_DWORD)
```

還沒測試在登入頁停留很久的情況。

### 6. 下載前一直轉圈

日誌出現 `WindowsVideoMedia error 0xc00d36bb`，之後沒有網路流量，也沒有寫入檔案。獨立測試結果：

| 環境 | 結果 |
|---|---|
| 沒有 GStreamer | 同樣的 `c00d36bb` |
| 有 GStreamer | 成功解出測試的 60 個畫格 |

補上後下載視窗正常出現。第一次建立外掛快取很慢，這台機器花了 166 秒，之後約 1 秒，建議先建好再開遊戲。

### 7. 可用空間不足

遊戲需要下載約 21.7 GB 的資源。只把下載資料夾用符號連結指到外接碟並不夠，遊戲仍顯示 C 槽的空間。

外接碟是 ExFAT，所以在上面建立 APFS 映像檔（sparsebundle，上限 80 GB），再把整個 Wine 環境放進去。下載完成後共用約 21 GB。如果內建硬碟空間足夠，可以跳過這一步。

### 8. 下載期間的圖形錯誤

下載資源時，日誌持續出現：

```text
Got null handle from IDXGIResource::GetSharedHandle.
```

這是 Unity 播放影片時的訊息。Wine 解碼影片用的貼圖沒有標成可共享，DXMT 因此回傳空的 handle，Unity 拿不到畫面。[Sikarugir #326](https://github.com/Sikarugir-App/Sikarugir/issues/326) 有相同症狀和解法。

`patch_wine.py` 讓 `MFCreateDXGIDeviceManager` 回傳 `E_NOTIMPL`，影片畫面就會改走一般記憶體。獨立測試 60 個畫格的結果：

| | 拿到畫面 |
|---|---:|
| 修改前 | 0，60 次都是空 handle |
| 修改後 | 60 |

目前只在下載畫面遇到這個問題。套用後還沒再遇到下載畫面，所以**遊戲內的效果還沒驗證**。

遊戲公告是遊戲自己的介面，沒有啟動內嵌瀏覽器。其他會用到瀏覽器的功能（可能是客服、儲值或外部活動頁）還沒測。

### 其他紀錄

遊玩期間，聊天連線曾中斷 2 次，原因不明，也沒看到影響其他功能。

## 環境組成

以 Gcenx Wine 11.0_1 為底，換上或加入：

| 檔案 | 來源 |
|---|---|
| `d3d11.dll`、`dxgi.dll`、`d3d10core.dll`、`winemetal.dll`、`winemetal.so` | Sikarugir 內附的 DXMT（測試版本 v0.80-244-g7c8dee1） |
| `mfplat.dll`、`userenv.dll` | Gcenx Wine 原檔，由 `patch_wine.py` 修正 |
| `winemac.drv` | Sikarugir Wine 11.0 |
| `winemac.so` | Sikarugir Wine 11.0，由 `patch_winemac.py` 修正 |
| GStreamer | Sikarugir App 內附 |

## 還沒確認

- 音效、實際幀率，以及超過 80 分鐘的穩定性（測試時是透過遠端桌面操作）
- 會開啟內嵌網頁的功能，以及在登入頁停留很久的情況
- 下載畫面的背景影片（問題 8 的修正）
- 聊天功能
- 遊戲更新。目前直接開主程式，沒有整合官方啟動器。官方啟動器曾在另一版 Wine（Sikarugir Wine 10）完成更新，這個組合還沒測
- 其他 Mac 機型、macOS 版本，以及其他 Wine 或 Sikarugir 版本
- 官方是否把 Wine 視為違規程式。問過兩次，沒有得到明確答案

## 服務條款與帳號風險

2026-12-22 查閱[官網連結的條款](https://www.neonapi.com/api/mobile/global/terms?app_id=5063&nation_cd=TW)。以下是整理，不是法律意見，各語言版本的內容也不同。

| 版本 | 相關內容 | 和這個專案的關係 |
|---|---|---|
| 繁體中文（2022-12-01）第七條第 5 款、韓文版的對應條款 | 不得製作、散佈、使用或廣告非官方提供或應允的電腦程式。違反時可限制使用遊戲 | 範圍很廣。照字面解讀，可能包含 Wine，也可能包含散佈這些腳本 |
| 英文（2024-11-20）第 10 條 (g) | 不得用未經核准的程式解除技術保護，或干擾遊戲正常運作 | 範圍較窄。這裡沒有這兩種行為 |
| 英文（2024-11-20）第 2 條 (a) | 不得修改或逆向工程遊戲程式 | 腳本不修改遊戲檔案，修正的都是 Wine 的檔案 |

- **官方客服的回覆（2026-12-22，共兩次）**：第一次詢問能否用 Wine 執行、能否公開安裝教學；第二次說明 Wine 是相容軟體，再次確認是否算違規。整理如下：
  - 使用非官方提供的程式可能被視為違反遊戲使用政策，帳號可能受到限制。
  - 不建議使用任何非官方提供的程式，後果由玩家自行承擔。
  - 沒有直接說明 Wine 是否違規，也沒有回答能否公開教學。**這不是同意。**
- 看過的條款沒有提到 Wine、模擬器或 macOS。
- 沒有找到因為使用 Wine 而被停權的案例，但這不代表安全。
- 這裡不提供也不支援外掛、自動化或修改遊戲的工具，也不接受相關的提問或貢獻。
- 權利人如果對內容有疑慮，請開 issue 聯絡。

## 授權與第三方元件

這個 repo 只有自己寫的腳本和文件，不散佈下列元件，請從各自的來源取得：

| 元件 | 授權 |
|---|---|
| Wine | LGPL 2.1 或更新版本 |
| DXMT | LGPL 2.1 或更新版本 |
| Sikarugir | 混合授權，Launcher 和 Creator 是專有軟體 |
| 遊戲 | 權利屬於 NEOWIZ、Gamfs。遊戲名稱只用來說明相容對象 |

這個 repo 自己的腳本和文件採用 [MIT 授權](LICENSE)，不適用於上面的元件。

## 後續待辦

- [ ] 請另一台 Mac 的人試裝
- [ ] 從官方安裝程式開始，完整測試一次
- [ ] 測試遊戲更新
- [ ] 確認內嵌網頁功能和下載畫面的影片（問題 5、8）

## 回報問題

請附上 Mac 機型、macOS 版本，以及卡在哪一步。**不要上傳**完整日誌、安裝資料夾或遊戲檔案。日誌和安裝資料夾可能含有登入資料，只貼相關的幾行，並先移除帳號資訊。

## 相關專案

- [Gcenx/macOS_Wine_builds](https://github.com/Gcenx/macOS_Wine_builds)
- [Sikarugir](https://github.com/Sikarugir-App/Sikarugir)
- [DXMT](https://github.com/3Shain/dxmt)

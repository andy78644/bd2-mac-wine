#!/bin/zsh
# 非官方工具，使用前請先看 README 的帳號風險說明。
# 建立一套全新的《棕色塵埃 2》Wine 環境。不會修改來源檔案，也不會覆寫既有資料夾。
set -euo pipefail
unsetopt noclobber 2>/dev/null || true
umask 077  # 安裝資料夾之後會存登入資料，只給本人讀取

usage() {
  cat <<'U'
用法: install.sh --wine <檔案> --sikarugir <App> --game <資料夾> --dest <新資料夾>

  --wine       wine-stable-11.0_1-macos-x64.tar.xz（Gcenx/macOS_Wine_builds）
  --sikarugir  用 Sikarugir 建立、含 Wine 11.0 引擎的 .app
  --game       官方 PC 版資料夾 BrownDust2_10000002（內有 BrownDust II.exe）
  --dest       要建立的資料夾，必須在 APFS 磁碟，且還不存在
U
  exit 1
}
die() { print -u2 "錯誤：$1"; exit 1; }
step() { print "\n[$((++n))/7] $1"; }
n=0

wine_tar='' app='' source_game='' dest=''
while (( $# )); do
  (( $# >= 2 )) || usage
  case "$1" in
    --wine) wine_tar="${2:A}" ;;
    --sikarugir) app="${2:A}" ;;
    --game) source_game="${2:A}" ;;
    --dest) dest="${2:A}" ;;
    *) usage ;;
  esac
  shift 2
done
[[ -n "$wine_tar" && -n "$app" && -n "$source_game" && -n "$dest" ]] || usage

here="${0:A:h}"
sik="$app/Contents/SharedSupport"
sikwine="$sik/wine/lib/wine"
dxmt="$sik/renderer/dxmt/wine"
gstsrc="$app/Contents/Frameworks/GStreamer.framework/Versions/Current"

step '檢查來源'
/usr/bin/arch -x86_64 /usr/bin/true 2>/dev/null || die '需要 Rosetta 2，請先執行：softwareupdate --install-rosetta'
[[ ! -e "$dest" ]] || die "目的地已存在：$dest"
[[ -d "${dest:h}" ]] || die "上層資料夾不存在：${dest:h}"
[[ -f "$source_game/BrownDust II.exe" ]] || die '遊戲資料夾裡沒有 BrownDust II.exe'
for f in "$sikwine/x86_64-unix/winemac.so" "$dxmt/x86_64-unix/winemetal.so" "$gstsrc/Libraries/libgstreamer-1.0.0.dylib"; do
  [[ -f "$f" ]] || die "Sikarugir App 缺少：$f"
done
sum=$(/usr/bin/shasum -a 256 "$wine_tar" | /usr/bin/cut -d' ' -f1)
[[ "$sum" == b50dc50ec7f41d58b115a6b685d4d1315ba3c797bd3aa0f49213f2703cb82388 ]] || die 'Wine 壓縮檔的 SHA-256 不符'
fs=$(/usr/sbin/diskutil info "$(/bin/df "${dest:h}" | /usr/bin/tail -1 | /usr/bin/awk '{print $1}')" | /usr/bin/awk -F': *' '/Type \(Bundle\)/{print $2}')
[[ "$fs" == apfs ]] || die "目的地不是 APFS（目前是 $fs）"
free=$(/bin/df -g "${dest:h}" | /usr/bin/tail -1 | /usr/bin/awk '{print $4}')
print "可用空間 ${free} GB"
(( free >= 30 )) || print '提醒：完整下載約需 25 GB，空間可能不夠。'

trap '(( $? == 0 )) || print -u2 "安裝沒有完成。需要紀錄請先保留 install.log，重試前再刪除：$dest"' EXIT
step '解壓縮 Wine'
/bin/mkdir -p "$dest/unpack"
log="$dest/install.log"
/usr/bin/tar -xf "$wine_tar" -C "$dest/unpack"
found=("$dest"/unpack/*.app/Contents/Resources/wine(N))
(( $#found == 1 )) || die '壓縮檔內容和預期不同'
/bin/mv "$found[1]" "$dest/wine"
/bin/rm -rf "$dest/unpack"
wl="$dest/wine/lib/wine"

step '加入 DXMT、視窗驅動與修正'
for f in d3d11 dxgi d3d10core winemetal; do /bin/cp "$dxmt/x86_64-windows/$f.dll" "$wl/x86_64-windows/"; done
/bin/cp "$dxmt/x86_64-unix/winemetal.so" "$wl/x86_64-unix/"
for a in x86_64-windows i386-windows; do /bin/cp "$sikwine/$a/winemac.drv" "$wl/$a/"; done
/bin/rm "$wl/x86_64-unix/winemac.so"
/usr/bin/python3 "$here/patch_winemac.py" "$sikwine/x86_64-unix/winemac.so" "$wl/x86_64-unix/winemac.so"
/usr/bin/python3 "$here/patch_wine.py" "$wl/x86_64-windows"

step '加入 GStreamer（第一次建立快取可能要幾分鐘）'
/bin/mkdir "$dest/gstreamer"
/bin/cp -R "$gstsrc/." "$dest/gstreamer/"  # Current 是捷徑，要複製內容
export GST_PLUGIN_SYSTEM_PATH="$dest/gstreamer/Libraries/gstreamer-1.0" GST_REGISTRY="$dest/gst-registry.bin"
"$dest/gstreamer/bin/gst-inspect-1.0" >/dev/null 2>>"$log" || die "GStreamer 無法執行，紀錄在 $log"
[[ -s "$GST_REGISTRY" ]] || die 'GStreamer 快取沒有建立'

step '建立 Wine 環境'
export WINEPREFIX="$dest/prefix" WINELOADER="$dest/wine/bin/wine" WINESERVER="$dest/wine/bin/wineserver"
export DYLD_FALLBACK_LIBRARY_PATH="$dest/gstreamer/Libraries:$dest/wine/lib:/usr/lib"
export WINEDLLOVERRIDES='mscoree,mshtml=' WINEDEBUG=-all,err+all
"$WINELOADER" wineboot --init >>"$log" 2>&1 || die "Wine 環境初始化失敗，紀錄在 $log"
"$WINESERVER" -w
/bin/cp "$dxmt/x86_64-windows/winemetal.dll" "$WINEPREFIX/drive_c/windows/system32/"
"$WINELOADER" reg add 'HKCU\Software\Wine\WineDbg' /v ShowCrashDialog /t REG_DWORD /d 0 /f >>"$log" 2>&1 || die "Wine 設定寫入失敗，紀錄在 $log"
"$WINESERVER" -w

# 登入用的內嵌瀏覽器要關閉硬體加速，否則登入頁會空白
webview="$WINEPREFIX/drive_c/users/$(/usr/bin/id -un)/AppData/LocalLow/Gamfs/BrownDust II/Vuplex.WebView/chromium-cache"
[[ -d "$WINEPREFIX/drive_c/users/$(/usr/bin/id -un)" ]] || die 'Wine 使用者資料夾和預期不同'
/bin/mkdir -p "$webview"
print -r -- '{"hardware_acceleration_mode":{"enabled":false}}' > "$webview/Local State"

step '複製遊戲'
game="$WINEPREFIX/drive_c/Neowiz/Browndust2/BrownDust2_10000002"
/bin/mkdir -p "$game"
/usr/bin/rsync -a --exclude '._*' --exclude '*.dxvk-cache' --exclude '*.log' "$source_game/" "$game/"

step '建立啟動檔'
# 寫成新檔而不用 cp，否則會帶到瀏覽器的下載標記，雙擊時被 Gatekeeper 擋下
/bin/cat "$here/play.command" > "$dest/play.command"
/bin/chmod +x "$dest/play.command"
"$dest/play.command" --check
print "\n完成。雙擊即可啟動：$dest/play.command"
print "提醒：這不是官方支援的執行方式，帳號可能受到限制，風險請自行評估。"

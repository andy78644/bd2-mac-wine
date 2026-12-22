#!/bin/zsh
# 由 install.sh 複製到安裝資料夾，路徑以自己所在位置為準。
set -eu
unsetopt noclobber 2>/dev/null || true
umask 077
base="${0:A:h}"
export WINEPREFIX="$base/prefix" WINELOADER="$base/wine/bin/wine" WINESERVER="$base/wine/bin/wineserver"
export DYLD_FALLBACK_LIBRARY_PATH="$base/gstreamer/Libraries:$base/wine/lib:/usr/lib"
export GST_PLUGIN_SYSTEM_PATH="$base/gstreamer/Libraries/gstreamer-1.0" GST_REGISTRY="$base/gst-registry.bin"
export WINEDLLOVERRIDES='mscoree,mshtml=;d3d11,dxgi,d3d10core,winemetal,vulkan-1=b'
export WINEDEBUG="${BD2_WINEDEBUG:--all,err+all}"
game="$WINEPREFIX/drive_c/Neowiz/Browndust2/BrownDust2_10000002"
for f in "$WINELOADER" "$WINESERVER" "$game/BrownDust II.exe" "$WINEPREFIX/user.reg"; do
  [[ -f "$f" ]] || { print "缺少檔案：$f"; exit 1; }
done
if [[ "${1:-}" == --check ]]; then print '環境檢查通過。'; exit 0; fi
if /bin/ps -axo command= | /usr/bin/grep -F "$base/wine/" | /usr/bin/grep -v grep | /usr/bin/grep -q wineserver; then
  if /bin/ps -axo command= | /usr/bin/grep -q '^BrownDust II\.exe'; then
    print '遊戲還在執行。若畫面已經消失，請先執行這個指令再重試：'
    print "WINEPREFIX=${(q)WINEPREFIX} ${(q)WINESERVER} -k"
    exit 0
  fi
  print '清除上次殘留的 Wine 程序…'
  "$WINESERVER" -k || true
  "$WINESERVER" -w
fi
cd "$game"
print '正在啟動棕色塵埃 2，遊戲期間請保持這個視窗開啟。'
exec "$WINELOADER" 'BrownDust II.exe' -screen-fullscreen 0 -screen-width 1280 -screen-height 720 > "$base/play.log" 2>&1

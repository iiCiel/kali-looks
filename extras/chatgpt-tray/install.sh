#!/bin/bash
# ChatGPT desktop (codex-desktop-linux): a proper menu bar icon instead of a blank white square.
# Run as yourself: ./install.sh   (asks for your password once)   ./install.sh --remove  undoes it.
#
# On Linux the app loads its tray icon from resources/icon-chatgpt.png (icon.png for Codex builds).
# The Linux build doesn't ship that file, so the app falls back to its full app icon: a white
# rounded square with a faint logo, which at menu bar size is just a white square.
# tray-icon.png is the official monochrome tray glyph from the macOS app (chatgptTemplate@2x.png),
# made white to match the menu bar. The file isn't owned by the package, so app updates keep it.
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
R=/opt/codex-desktop/resources
[ -d "$R" ] || { echo "ChatGPT desktop (/opt/codex-desktop) isn't installed: nothing to do."; exit 0; }

if [ "$1" = --remove ]; then
  pkexec rm -f "$R/icon-chatgpt.png" "$R/icon.png"
  echo "Removed. Quit ChatGPT and open it again."
  exit 0
fi

pkexec sh -c "install -m 644 '$D/tray-icon.png' '$R/icon-chatgpt.png' && install -m 644 '$D/tray-icon.png' '$R/icon.png'"
echo "Installed. Quit ChatGPT from its menu bar icon (Quit), then open it again."

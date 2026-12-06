#!/bin/bash
# ChatGPT desktop (codex-desktop-linux): a proper menu bar icon instead of a blank white square.
# Run as yourself: ./install.sh   (asks for your password once)   ./install.sh --remove  undoes it.
#
# On Linux the app loads its tray icon from icon-chatgpt.png (icon.png for Codex builds), and
# falls back to its full app icon (a white rounded square with a faint logo, so at menu bar size
# just a white square) when that file is missing. The Linux build doesn't ship it.
# Where it looks: Electron calls the app "not packaged" whenever its binary is named `electron`,
# which it is here (/opt/codex-desktop/electron), so the app takes the developer path,
# <repo>/electron/src/icons/, and <repo> works out to /opt/codex-desktop/resources. The first
# version of this fix only filled resources/ (the packaged path), which the app never reads.
# Both places get it, so it keeps working if a later build renames the binary.
# tray-icon.png is the official monochrome tray glyph from the macOS app (chatgptTemplate@2x.png),
# made white to match the menu bar. These files aren't owned by the package, so app updates keep them.
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
R=/opt/codex-desktop/resources
I=$R/electron/src/icons
[ -d "$R" ] || { echo "ChatGPT desktop (/opt/codex-desktop) isn't installed: nothing to do."; exit 0; }

if [ "$1" = --remove ]; then
  pkexec sh -c "rm -f '$R/icon-chatgpt.png' '$R/icon.png' '$I/icon-chatgpt.png' '$I/icon.png'; rmdir -p '$I' 2>/dev/null; true"
  echo "Removed. Quit ChatGPT and open it again."
  exit 0
fi

pkexec sh -c "mkdir -p '$I' && for f in '$R/icon-chatgpt.png' '$R/icon.png' '$I/icon-chatgpt.png' '$I/icon.png'; do install -m 644 '$D/tray-icon.png' \"\$f\"; done"
echo "Installed. Quit ChatGPT from its menu bar icon (Quit), then open it again."

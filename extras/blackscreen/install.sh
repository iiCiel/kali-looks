#!/bin/bash
# Install Blackout (blackscreen) for you. Run as yourself (not root): ./install.sh
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
install -Dm755 "$D/blackscreen" "$HOME/.local/bin/blackscreen"
CC="$HOME/.local/share/plasma/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter"
if [ -d "$CC" ]; then
  python3 "$D/patch-controlcenter-blackscreen.py" "$CC"
  systemctl --user restart plasma-plasmashell 2>/dev/null || true
else
  echo "No macOS Tahoe Control Center here yet: after 'looks setup macos', run:"
  echo "  python3 $D/patch-controlcenter-blackscreen.py && systemctl --user restart plasma-plasmashell"
fi
echo "Black Screen installed. Control Center → Blackout, or run: blackscreen"

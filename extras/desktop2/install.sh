#!/bin/bash
# Install Desktop 2 for you. Run as yourself (not root): ./install.sh
# Asks for your password once (for the parts that go in /usr/local).
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
pkexec bash "$D/install-root.sh"
install -Dm755 "$D/desktop2" "$HOME/.local/bin/desktop2"
mkdir -p "$HOME/.local/share/applications"
sed "s|@HOME@|$HOME|g" "$D/desktop2.desktop.in" > "$HOME/.local/share/applications/desktop2.desktop"
CC="$HOME/.local/share/plasma/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter"
if [ -d "$CC" ]; then
  python3 "$D/patch-controlcenter-desktop2.py" "$CC"
  systemctl --user restart plasma-plasmashell 2>/dev/null || true
else
  echo "No macOS Tahoe Control Center here yet: after 'looks setup macos', run:"
  echo "  python3 $D/patch-controlcenter-desktop2.py && systemctl --user restart plasma-plasmashell"
fi
echo "Desktop 2 installed. Open it from Control Center → Desktop 2, or run: desktop2"

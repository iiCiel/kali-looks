#!/bin/bash
# Install Startup Apps & Services for you. Run as yourself (not root): ./install.sh
# Asks for your password once (for the system-service helper in /usr/local).
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
python3 -c 'import PyQt6.QtWidgets' 2>/dev/null || pkexec apt-get install -y python3-pyqt6
pkexec bash "$D/install-root.sh"
install -Dm755 "$D/startup-settings" "$HOME/.local/bin/startup-settings"
desk=$(sed "s|@BIN@|$HOME/.local/bin|g" "$D/startup-settings.desktop.in")
# the app menus (and Xfce's Settings Manager, from its Categories)
install -d "$HOME/.local/share/applications"
printf '%s\n' "$desk" > "$HOME/.local/share/applications/startup-settings.desktop"
# Plasma's System Settings (every KDE look): System > Startup Apps & Services, next to Autostart
install -d "$HOME/.local/share/plasma/systemsettings/externalmodules"
printf '%s\n' "$desk" | sed 's/^Type=Application/Type=Service/' \
  > "$HOME/.local/share/plasma/systemsettings/externalmodules/startup-settings.desktop"
update-desktop-database -q "$HOME/.local/share/applications" 2>/dev/null || true
kbuildsycoca6 >/dev/null 2>&1 || true
echo "Startup Apps & Services installed. Open it from System Settings (System > Startup Apps & Services),"
echo "the app menu, Xfce's Settings Manager, or run: startup-settings"

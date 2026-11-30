#!/bin/bash
# Tablet mode for 2-in-1 laptops, and pen apps. Run as yourself: ./install.sh
# Asks for your password once.
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
pkexec bash "$D/install-root.sh"
install -Dm755 "$D/kali-looks-tablet" "$HOME/.local/bin/kali-looks-tablet"
# Rnote: a pen-first notebook like Samsung Notes / GoodNotes (Flathub, for you only)
if command -v flatpak >/dev/null; then
  flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
  flatpak install --user -y --noninteractive flathub com.github.flxzt.rnote >/dev/null || \
    echo "  ! Rnote didn't install (flatpak install --user flathub com.github.flxzt.rnote)"
fi
# start it now in the session you're in (from now on it starts at login)
if [ -n "${DISPLAY:-}" ]; then
  pkill -u "$(id -u)" -f "kali-looks-tablet$" 2>/dev/null || true
  setsid "$HOME/.local/bin/kali-looks-tablet" >/dev/null 2>&1 < /dev/null &
fi
echo "Tablet mode is on: fold the laptop back and the screen turns with it, the keyboard and"
echo "touchpad switch off and the on-screen keyboard comes up in text boxes."
echo "Rotation lock: kali-looks-tablet toggle.  Pen apps: Rnote and Xournal++ (notes), Krita (drawing)."

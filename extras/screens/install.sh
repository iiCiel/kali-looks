#!/bin/bash
# Screens never overlap, in every KDE look. Run as yourself: ./install.sh  (no password needed)
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
install -Dm755 "$D/kali-looks-screens" "$HOME/.local/bin/kali-looks-screens"
# ~/.local/share, not ~/.config: every look shares it, so one copy is on in all of them
U=$HOME/.local/share/systemd/user
install -Dm644 "$D/kali-looks-screens.path" "$U/kali-looks-screens.path"
install -Dm644 "$D/kali-looks-screens.service" "$U/kali-looks-screens.service"
mkdir -p "$U/default.target.wants" "$HOME/.local/share/kscreen/outputs"
ln -sfn ../kali-looks-screens.path "$U/default.target.wants/kali-looks-screens.path"
"$HOME/.local/bin/kali-looks-screens"
systemctl --user daemon-reload
systemctl --user restart kali-looks-screens.path
echo "Screens: overlaps and gaps are fixed by themselves from now on (kali-looks-screens --check looks for any)."

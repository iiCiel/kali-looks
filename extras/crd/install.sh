#!/bin/bash
# Chrome Remote Desktop that shows your real screen. Run as yourself (not root): ./install.sh
# Asks for your password once. Then register the laptop (see the last lines it prints).
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
pkexec bash "$D/install-root.sh"
# the separate desktop it opens when you aren't logged in at the laptop
if [ ! -e "$HOME/.chrome-remote-desktop-session" ]; then
  install -m 644 "$D/chrome-remote-desktop-session" "$HOME/.chrome-remote-desktop-session"
fi
if ls "$HOME"/.config/chrome-remote-desktop/host#*.json >/dev/null 2>&1; then
  echo "Chrome Remote Desktop installed; this laptop is already registered."
else
  echo "Chrome Remote Desktop installed. Last step, signed in to your Google account:"
  echo "  1. Open https://remotedesktop.google.com/headless , click Begin, Next, Authorize."
  echo "  2. Copy the Debian Linux command. Before running it, change --name=\$(hostname) to a"
  echo "     name no other computer of yours uses (e.g. --name=\"$(hostname) Kali\")."
  echo "  3. Run it in a terminal here and pick a PIN of 6+ digits."
fi

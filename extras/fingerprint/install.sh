#!/bin/bash
# Fingerprint login (like Windows Hello): run as yourself in a terminal: ./install.sh
# Asks for your password once, then asks you to touch the reader several times to save
# your right index finger. Undo: ./install.sh remove
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
if [ "${1:-}" = remove ]; then
  pkexec bash "$D/install-root.sh" remove
  exit 0
fi
pkexec bash "$D/install-root.sh"
if ! fprintd-list "$USER" 2>/dev/null | grep -q -E '^ - #'; then
  echo
  echo "Now save a finger: touch the fingerprint reader each time it asks (about 10 times),"
  echo "lifting your finger in between and moving it a little each time."
  # saving a finger needs your password (polkit), which fprintd-enroll can't ask for in a
  # terminal outside the desktop's own session: pkexec asks right here instead
  pkexec fprintd-enroll -f right-index-finger "$USER"
fi
fprintd-list "$USER"
echo
echo "Done. At the login screen, pick your name and touch the reader (or wait 10 seconds for"
echo "the password box). The KDE lock screen takes a finger or the password."
echo "More fingers: System Settings > Users > Configure Fingerprint Authentication."

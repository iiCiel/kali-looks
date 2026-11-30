#!/bin/bash
# Root parts of the touchpad fix. Run through ./install.sh (it asks for your password).
#   install-root.sh <touchegg .deb already checked by install.sh>
set -e
S=$(dirname "$(readlink -f "$0")")
DEB=$1
TOUCHEGG_SHA256=8e76be8b3bcbd62f0710b8686d896aa9abe22de3a81ab8c4013799ca8522ab5c
export DEBIAN_FRONTEND=noninteractive
# xinput: to switch tapping on in the running session (and check it)
command -v xinput >/dev/null || apt-get install -y --no-install-recommends xinput >/dev/null
# Touchégg 2.0.18 (not in Kali's archive): the official release .deb, pinned by its SHA-256
if [ "$(dpkg-query -W -f='${Version}' touchegg 2>/dev/null)" != 2.0.18 ]; then
  echo "$TOUCHEGG_SHA256  $DEB" | sha256sum -c --status || { echo "touchegg .deb doesn't match its checksum"; exit 1; }
  apt-get install -y "$DEB" >/dev/null
fi
systemctl enable --now touchegg.service >/dev/null 2>&1
# tap to click for every session and the login screen
install -o root -g root -m 644 "$S/41-kali-looks-touchpad.conf" /etc/X11/xorg.conf.d/41-kali-looks-touchpad.conf
echo "Touchpad: root parts installed"

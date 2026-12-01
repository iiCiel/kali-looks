#!/bin/bash
# Root parts of fingerprint login. Run through ./install.sh (it asks for your password).
#   install-root.sh          install
#   install-root.sh remove   back to password only
set -e
export DEBIAN_FRONTEND=noninteractive
D=$(cd "$(dirname "$0")" && pwd)
PAM=/etc/pam.d/lightdm
MARK='# kali-looks: fingerprint login'
# finger OR password at the same time (see pam_kalilooks_fingerprint.c for why not the stock
# pam_fprintd, which wants the finger first and shows the password box only after a timeout)
LINE="auth  sufficient  pam_kalilooks_fingerprint.so max-tries=5  $MARK"
SECDIR=$(dirname "$(find /usr/lib /lib -name pam_unix.so -path '*security*' 2>/dev/null | head -1)")
[ -d "$SECDIR" ] || SECDIR=/usr/lib/x86_64-linux-gnu/security

if [ "${1:-}" = remove ]; then
  sed -i "/$MARK/d" "$PAM"
  rm -f "$SECDIR/pam_kalilooks_fingerprint.so"
  echo "Fingerprint login removed (the KDE lock screen still offers it while fprintd is installed)."
  exit 0
fi

apt-get install -y --no-install-recommends fprintd libpam-fprintd libpam0g-dev gcc libc6-dev >/dev/null
# Debian turns fingerprint on for every password prompt (common-auth). Then sudo, admin
# prompts and the KDE lock screen's password box all wait up to 10 s for a finger before
# taking the password. Keep it to where it's wanted: the login screen (below) and the KDE
# lock screen, which checks the finger and the password side by side (kde-fingerprint).
pam-auth-update --package --disable fprintd 2>/dev/null || true

# build the module (it's small; built here so it always matches this system's PAM)
tmp=$(mktemp -d)
gcc -shared -fPIC -O2 -Wall -o "$tmp/pam_kalilooks_fingerprint.so" \
  "$D/pam_kalilooks_fingerprint.c" -lpam -lpthread
install -m 644 "$tmp/pam_kalilooks_fingerprint.so" "$SECDIR/pam_kalilooks_fingerprint.so"
rm -rf "$tmp"

# LightDM's login screen: the password box right away, and the reader listening alongside it
sed -i "/$MARK/d" "$PAM"   # the old finger-first line, or an earlier copy of this one
sed -i "0,/^@include common-auth/s||$LINE\n@include common-auth|" "$PAM"
grep -q "$MARK" "$PAM" || { echo "Couldn't add fingerprint to $PAM"; exit 1; }
echo "Fingerprint: login screen takes your finger or your password, whichever comes first"

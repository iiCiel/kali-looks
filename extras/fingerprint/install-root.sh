#!/bin/bash
# Root parts of fingerprint login. Run through ./install.sh (it asks for your password).
#   install-root.sh          install
#   install-root.sh remove   back to password only
set -e
export DEBIAN_FRONTEND=noninteractive
PAM=/etc/pam.d/lightdm
LINE='auth  sufficient  pam_fprintd.so max-tries=3 timeout=10  # kali-looks: fingerprint login'

if [ "${1:-}" = remove ]; then
  sed -i '/# kali-looks: fingerprint login/d' "$PAM"
  echo "Fingerprint login removed (the KDE lock screen still offers it while fprintd is installed)."
  exit 0
fi

apt-get install -y --no-install-recommends fprintd libpam-fprintd >/dev/null
# Debian turns fingerprint on for every password prompt (common-auth). Then sudo, admin
# prompts and the KDE lock screen's password box all wait up to 10 s for a finger before
# taking the password. Keep it to where it's wanted: the login screen (below) and the KDE
# lock screen, which checks the finger and the password side by side (kde-fingerprint).
pam-auth-update --package --disable fprintd 2>/dev/null || true
# LightDM's login screen: touch the reader, or wait 10 s (or 3 misses) for the password box
if ! grep -q '# kali-looks: fingerprint login' "$PAM"; then
  sed -i "0,/^@include common-auth/s||$LINE\n@include common-auth|" "$PAM"
fi
grep -q '# kali-looks: fingerprint login' "$PAM" || { echo "Couldn't add fingerprint to $PAM"; exit 1; }
echo "Fingerprint: fprintd installed, login screen set up"

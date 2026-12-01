#!/bin/bash
# Root parts of Chrome Remote Desktop. Run through ./install.sh (it asks for your password).
set -e
S=$(dirname "$(readlink -f "$0")")
U=$(id -nu "${PKEXEC_UID:?run through ./install.sh}")

# Google's package, from Google's own apt repository
if ! dpkg -s chrome-remote-desktop >/dev/null 2>&1; then
  curl -fsSL https://dl.google.com/linux/linux_signing_key.pub \
    | gpg --dearmor --yes -o /usr/share/keyrings/chrome-remote-desktop.gpg
  echo "deb [arch=amd64 signed-by=/usr/share/keyrings/chrome-remote-desktop.gpg] https://dl.google.com/linux/chrome-remote-desktop/deb stable main" \
    > /etc/apt/sources.list.d/chrome-remote-desktop.list
  # only Google's list is fetched; List-Cleanup=0 keeps the others (without it apt deletes
  # Kali's own package list, and nothing can be installed until a full apt update)
  apt-get update -o Dir::Etc::sourcelist=/dev/null -o Dir::Etc::sourceparts=- \
    -o Dir::Etc::SourceList=/etc/apt/sources.list.d/chrome-remote-desktop.list \
    -o APT::Get::List-Cleanup=0 >/dev/null
  # Kali's list too, if it's missing (CRD needs xbase-clients and the dummy X driver from it)
  apt-cache policy xserver-xorg-video-dummy | grep -q 'Candidate: [0-9]' || apt-get update >/dev/null
  DEBIAN_FRONTEND=noninteractive apt-get install -y chrome-remote-desktop x11-utils
fi
# older CRD versions had their own group (159 doesn't)
if getent group chrome-remote-desktop >/dev/null; then usermod -a -G chrome-remote-desktop "$U"; fi

# Show the laptop's own screen when you're logged in at it (kali-crd-mirror), and keep
# that after Chrome Remote Desktop updates (apt hook)
install -o root -g root -m 755 "$S/kali-crd-mirror" /usr/local/libexec/kali-crd-mirror
install -o root -g root -m 644 "$S/99kali-crd-mirror" /etc/apt/apt.conf.d/99kali-crd-mirror
/usr/bin/python3 -I /usr/local/libexec/kali-crd-mirror

# Chrome Remote Desktop starts your sound at boot, before you log in, and the laptop's
# speakers and mic then never show up ("Dummy Output", "no microphone found"). This
# restarts WirePlumber once you're logged in, in every look.
install -o root -g root -m 644 "$S/audio-after-login.service" /etc/systemd/user/kali-looks-audio-after-login.service
systemctl --global enable kali-looks-audio-after-login.service >/dev/null 2>&1
echo "Chrome Remote Desktop: root parts installed"

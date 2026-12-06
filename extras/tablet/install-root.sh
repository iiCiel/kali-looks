#!/bin/bash
# Root parts of tablet mode. Run through ./install.sh (it asks for your password).
set -e
S=$(dirname "$(readlink -f "$0")")
export DEBIAN_FRONTEND=noninteractive
# iio-sensor-proxy: the accelerometer; onboard: the on-screen keyboard; xinput/xrandr:
# turning the screen and pointing the pen; python3-xlib: hearing about new devices and
# monitors without polling; Xournal++ (handwritten notes, PDF markup) and
# Krita (drawing) both read the pen's pressure and tilt
apt-get install -y --no-install-recommends iio-sensor-proxy onboard xinput x11-xserver-utils \
  python3-xlib xournalpp krita >/dev/null
install -o root -g root -m 644 "$S/70-kali-looks-tablet-switch.rules" /etc/udev/rules.d/70-kali-looks-tablet-switch.rules
udevadm control --reload
udevadm trigger --subsystem-match=input --action=change
install -o root -g root -m 644 "$S/kali-looks-tablet.desktop" /etc/xdg/autostart/kali-looks-tablet.desktop
echo "Tablet mode: root parts installed"

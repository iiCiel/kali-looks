#!/bin/bash
# Root parts of Startup Apps & Services. Run through ./install.sh (it asks for your password).
set -e
S=$(dirname "$(readlink -f "$0")")
install -o root -g root -m 755 "$S/kali-looks-startup-root" /usr/local/sbin/kali-looks-startup-root
install -o root -g root -m 644 "$S/local.kali-looks.startup.policy" /usr/share/polkit-1/actions/local.kali-looks.startup.policy
install -o root -g root -m 644 "$S/startup-measure.desktop" /etc/xdg/autostart/kali-looks-startup-measure.desktop
install -d -o root -g root -m 755 /var/lib/kali-looks-startup
echo "Startup Apps & Services: root parts installed"

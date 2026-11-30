#!/bin/bash
# Root parts of Desktop 2. Run through ./install.sh (it asks for your password).
set -e
S=$(dirname "$(readlink -f "$0")")
need=""
command -v systemd-nspawn >/dev/null || need="$need systemd-container"
command -v xauth >/dev/null || need="$need xauth"
command -v Xvfb >/dev/null || need="$need xvfb"
command -v mkfs.ext4 >/dev/null || need="$need e2fsprogs"
[ -n "$need" ] && apt-get install -y $need >/dev/null
install -o root -g root -m 755 "$S/desktop2-root" /usr/local/sbin/desktop2-root
install -d -o root -g root -m 755 /usr/local/lib/desktop2
install -o root -g root -m 755 "$S/inside" /usr/local/lib/desktop2/inside
install -o root -g root -m 755 "$S/desktop2-keep" /usr/local/lib/desktop2/desktop2-keep
install -o root -g root -m 644 "$S/desktop2-keep.servicemenu" /usr/local/lib/desktop2/desktop2-keep.servicemenu
install -o root -g root -m 644 "$S/local.desktop2.policy" /usr/share/polkit-1/actions/local.desktop2.policy
echo "Desktop 2: root parts installed"

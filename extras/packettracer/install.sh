#!/bin/bash
# Cisco Packet Tracer's files as its own: run as yourself after installing Packet Tracer.
#  - .pkt files are Packet Tracer networks (Wireshark claims *.pkt too, and won)
#  - Packet Tracer's own file icons for .pkt .pka .pkz .pks .pksz (as on Windows)
#  - double-click opens them in Packet Tracer
# No password needed: it all goes in ~/.local/share.
set -e
D=$(cd "$(dirname "$0")" && pwd)
S=${XDG_DATA_HOME:-$HOME/.local/share}
install -Dm644 "$D/kali-looks-packettracer.xml" "$S/mime/packages/kali-looks-packettracer.xml"
update-mime-database "$S/mime"
python3 "$D/make-icons.py" || true
touch "$S/icons/hicolor"
gtk-update-icon-cache -q -t -f "$S/icons/hicolor" 2>/dev/null || true
app=$(ls "$S/applications"/CiscoPacketTracer-*.desktop /usr/share/applications/CiscoPacketTracer-*.desktop 2>/dev/null \
      | grep -v Ptsa | head -1 || true)
if [ -n "$app" ]; then
  for t in pkt pka pkz pks pksz; do xdg-mime default "$(basename "$app")" "application/x-$t" 2>/dev/null; done
fi
kbuildsycoca6 >/dev/null 2>&1 || true
echo "Packet Tracer files set up: .pkt files open with $(xdg-mime query default application/x-pkt)"

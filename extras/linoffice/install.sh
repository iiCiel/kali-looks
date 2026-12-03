#!/bin/bash
# LinOffice (Microsoft Office in a Windows container, shown over FreeRDP RemoteApp) on more
# than one screen. Run as yourself: ./install.sh  (no password needed)
#  - default: adds /multimon to RDP_FLAGS, so Windows sees every screen and an Office window
#    dragged to another monitor stays there (without it Windows knows only one screen and
#    pulls the window back onto it)
#  - --one-screen: if /multimon gives black Office windows (a FreeRDP bug), keep Office on the
#    primary screen only (/monitors:<id>) instead; it no longer jumps back
#  - --remove: takes both out again
# Takes effect the next time an Office app starts (close every Office window first).
set -e
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }

CONF=${LINOFFICE_CONF:-$HOME/.local/bin/linoffice/config/linoffice.conf}
[ -f "$CONF" ] || { echo "LinOffice isn't installed ($CONF not found). Nothing to do."; exit 0; }
grep -q '^RDP_FLAGS=' "$CONF" || echo 'RDP_FLAGS="/cert:ignore /sound /microphone"' >> "$CONF"

mode=${1:-multimon}
case "$mode" in multimon|--one-screen|--remove) ;; *) echo "Usage: $0 [--one-screen|--remove]"; exit 1;; esac

# current flags without our two, then add back the one asked for
flags=$(sed -n 's/^RDP_FLAGS="\(.*\)".*/\1/p' "$CONF" | tail -1)
flags=$(echo " $flags " | sed -E 's# /multimon\b# #g; s# /monitors:[0-9,]+# #g; s/  +/ /g; s/^ //; s/ $//')
case "$mode" in
  multimon) flags="$flags /multimon" ;;
  --one-screen)
    fr=$(grep -s '^FREERDP_COMMAND=' "$CONF" | sed -E 's/^FREERDP_COMMAND="?([^"]*)"?.*/\1/')
    fr=${fr:-xfreerdp3}
    id=$(DISPLAY=${DISPLAY:-:0} $fr /list:monitor 2>/dev/null | sed -nE 's/^\s*\*\s*\[([0-9]+)\].*/\1/p' | head -1)
    flags="$flags /monitors:${id:-0}" ;;
esac
flags=${flags# }

[ -f "$CONF.kali-looks.bak" ] || cp "$CONF" "$CONF.kali-looks.bak"
sed -i "s#^RDP_FLAGS=.*#RDP_FLAGS=\"$flags\"#" "$CONF"
echo "LinOffice: RDP_FLAGS=\"$flags\". Close every Office window; it applies the next time one opens."

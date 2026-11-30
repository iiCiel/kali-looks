#!/bin/bash
# Touchpad: tap to click and pinch to zoom, in every look. Run as yourself: ./install.sh
# Asks for your password once.
#  - tap to click: an Xorg setting (every session and the login screen), plus KDE's own
#    Touchpad setting turned on in each KDE look (KDE applies its saved setting at login,
#    and with none saved it puts libinput's default back: off)
#  - pinch to zoom: Touchégg turns a two-finger pinch into Ctrl + / Ctrl - (KWin on X11
#    has no touchpad gestures of its own)
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }
URL=https://github.com/JoseExposito/touchegg/releases/download/2.0.18/touchegg_2.0.18_amd64.deb
DEB=$(mktemp -d)/touchegg_2.0.18_amd64.deb
if [ "$(dpkg-query -W -f='${Version}' touchegg 2>/dev/null)" != 2.0.18 ]; then
  echo "Downloading Touchégg 2.0.18…"
  curl -fsSL -o "$DEB" "$URL"
  chmod 644 "$DEB"; chmod 755 "$(dirname "$DEB")"
fi
pkexec bash "$D/install-root.sh" "$DEB"
rm -rf "$(dirname "$DEB")"

CFG_ROOT=${XDG_DATA_HOME:-$HOME/.local/share}/kali-looks/config
if [ -d "$CFG_ROOT/base" ]; then
  # kali-looks: each look has its own ~/.config. Settings go in your own (base) one, and
  # every look gets them; new looks copy them from base when they're set up.
  dirs="$CFG_ROOT/base"
  for d in "$CFG_ROOT"/*/; do d=${d%/}; [ "$d" = "$CFG_ROOT/base" ] || dirs="$dirs $d"; done
else
  dirs=$(readlink -f "${XDG_CONFIG_HOME:-$HOME/.config}")
fi
first=${dirs%% *}

# pinch to zoom: Touchégg runs kali-looks-pinch, which magnifies the screen (KWin's Zoom)
install -Dm755 "$D/kali-looks-pinch" "$HOME/.local/bin/kali-looks-pinch"
conf=$(sed "s|>kali-looks-pinch |>$HOME/.local/bin/kali-looks-pinch |" "$D/touchegg.conf")
mkdir -p "$first/touchegg"
printf '%s\n' "$conf" > "$first/touchegg/touchegg.conf"
for d in $dirs; do
  [ "$d" = "$first" ] && continue
  if [ -L "$d/touchegg" ] || [ ! -e "$d/touchegg" ]; then ln -sfn "$first/touchegg" "$d/touchegg"
  else printf '%s\n' "$conf" > "$d/touchegg/touchegg.conf"; fi
done

# tap to click in KDE's Touchpad settings (left alone where you've set it yourself)
names=$(sed -n 's/^N: Name="\(.*[Tt]ouch[Pp]ad.*\)"$/\1/p' /proc/bus/input/devices | sort -u)
kw=$(command -v kwriteconfig6 || command -v kwriteconfig5 || true)
kr=$(command -v kreadconfig6 || command -v kreadconfig5 || true)
if [ -n "$kw" ] && [ -n "$names" ]; then
  for d in $dirs; do
    while IFS= read -r n; do
      [ -n "$n" ] || continue
      f="$d/touchpadxlibinputrc"
      [ -n "$("$kr" --file "$f" --group "$n" --key tapToClick 2>/dev/null)" ] && continue
      "$kw" --file "$f" --group "$n" --key tapToClick true
    done <<< "$names"
  done
fi

# now, in the session you're in: tapping on, and the gesture client running
if [ -n "${DISPLAY:-}" ] && command -v xinput >/dev/null; then
  while IFS= read -r n; do
    [ -n "$n" ] && xinput set-prop "$n" "libinput Tapping Enabled" 1 2>/dev/null || true
  done <<< "$names"
fi
if [ -n "${DISPLAY:-}" ] && ! pgrep -u "$(id -u)" -x touchegg >/dev/null; then
  setsid touchegg >/dev/null 2>&1 < /dev/null &
fi
echo "Touchpad: tap to click is on, and pinching two fingers magnifies the screen (KDE looks)."
echo "Touch screen and pen: real touch and palm rejection from your next login."

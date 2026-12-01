#!/bin/bash
# Bluetooth audio, Windows-style. Run as yourself: ./install.sh  (no password needed)
#  - a headset you connect becomes the sound output right away (pipewire-pulse's
#    switch-on-connect), in every look
#  - the volume keys go all the way up on Bluetooth headsets: WirePlumber's "auto-switch to
#    headset profile" puts a stand-in device in front of the headset, and Plasma's volume keys
#    can't raise that one past the headset's own level. With it off, the headset is a normal
#    device. Its microphone is then used only when you pick "Headset Head Unit" in
#    Settings > Sound (Bluetooth can't do good sound and the mic at once anyway).
set -e
D=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, not root."; exit 1; }

CFG_ROOT=${XDG_DATA_HOME:-$HOME/.local/share}/kali-looks/config
if [ -d "$CFG_ROOT/base" ]; then
  # kali-looks: each look has its own ~/.config. The file goes in your own (base) one and
  # every look links to it.
  dirs="$CFG_ROOT/base"
  for d in "$CFG_ROOT"/*/; do d=${d%/}; [ "$d" = "$CFG_ROOT/base" ] || dirs="$dirs $d"; done
else
  dirs=$(readlink -f "${XDG_CONFIG_HOME:-$HOME/.config}")
fi
first=${dirs%% *}
sub=pipewire/pipewire-pulse.conf.d
install -Dm644 "$D/50-kali-looks-switch-on-connect.conf" "$first/$sub/50-kali-looks-switch-on-connect.conf"
for d in $dirs; do
  [ "$d" = "$first" ] && continue
  if [ -L "$d/$sub" ] || [ ! -e "$d/$sub" ]; then mkdir -p "$d/pipewire"; ln -sfn "$first/$sub" "$d/$sub"
  else install -m644 "$D/50-kali-looks-switch-on-connect.conf" "$d/$sub/"; fi
done

# WirePlumber keeps this in ~/.local/state, which every look shares
st=${XDG_STATE_HOME:-$HOME/.local/state}/wireplumber/sm-settings
if command -v wpctl >/dev/null && wpctl settings --save bluetooth.autoswitch-to-headset-profile false >/dev/null 2>&1; then :
else
  mkdir -p "$(dirname "$st")"
  grep -q '^\[sm-settings\]' "$st" 2>/dev/null || echo '[sm-settings]' >> "$st"
  sed -i '/^bluetooth.autoswitch-to-headset-profile=/d' "$st"
  sed -i '/^\[sm-settings\]/a bluetooth.autoswitch-to-headset-profile=false' "$st"
fi

# now: reload both (sound cuts out for a second)
systemctl --user restart wireplumber pipewire-pulse 2>/dev/null || true
echo "Audio: headsets become the output when they connect, and the volume keys go to 100%."

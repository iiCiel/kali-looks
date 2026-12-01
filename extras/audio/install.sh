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

# volume boost: Plasma's "Raise maximum volume" (up to 150%), for the volume keys, the sound
# icon and Settings > Sound, in every look (each has its own plasmaparc)
kw=$(command -v kwriteconfig6 || command -v kwriteconfig5 || true)
for d in $dirs; do
  if [ -n "$kw" ]; then "$kw" --file "$d/plasmaparc" --group General --key RaiseMaximumVolume true
  else
    f="$d/plasmaparc"; touch "$f"; sed -i '/^RaiseMaximumVolume=/d' "$f"
    grep -q '^\[General\]' "$f" || echo '[General]' >> "$f"
    sed -i '/^\[General\]/a RaiseMaximumVolume=true' "$f"
  fi
done

# now: reload both (sound cuts out for a second)
systemctl --user restart wireplumber pipewire-pulse 2>/dev/null || true
# A connected Bluetooth headset loses its music link (A2DP) when WirePlumber restarts and
# comes back in call mode only (mono, phone quality). Ask it for the music link again.
A2DP=0000110b-0000-1000-8000-00805f9b34fb
if command -v bluetoothctl >/dev/null; then
  sleep 3
  for m in $(timeout 5 bluetoothctl devices Connected 2>/dev/null | awk '{print $2}'); do
    timeout 5 bluetoothctl info "$m" 2>/dev/null | grep -qi "$A2DP" || continue
    timeout 20 bluetoothctl connect "$m" "$A2DP" >/dev/null 2>&1 || true
  done
fi
# the volume keys read that setting only when KDE's daemon starts (reloading just its audio
# module leaves the keys dead until the next login), so restart the whole daemon
if systemctl --user -q is-active plasma-kded6.service 2>/dev/null; then
  systemctl --user restart plasma-kded6.service || true
fi
echo "Audio: headsets become the output when they connect, and the volume keys go up to 150%."

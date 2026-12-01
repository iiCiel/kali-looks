# Audio

`./install.sh` (as yourself, no password). Sound cuts out for a second while it reloads.

- **Headset becomes the output when it connects**, like Windows, and sound goes back to the laptop
  when it disconnects. pipewire-pulse's `module-switch-on-connect`, in
  `~/.config/pipewire/pipewire-pulse.conf.d/` of your own config, linked into every look.
- **Volume keys go to 100% on Bluetooth headsets.** WirePlumber's "auto-switch to headset profile"
  (on by default) puts a stand-in sink in front of the headset; Plasma's volume keys can't raise
  that sink past the headset's own level (they stopped at 55%). The installer turns that setting
  off (`wpctl settings --save bluetooth.autoswitch-to-headset-profile false`, kept in
  `~/.local/state/wireplumber`). The headset is then a normal device.
- **Volume boost past 100%** (up to 150%), like VLC's boost: Plasma's "Raise maximum volume"
  (`RaiseMaximumVolume=true` in `plasmaparc`, every look). Works for the volume keys, the sound
  icon's slider and System Settings > Sound. Above 100% the sound is amplified in software and
  can distort or clip.

Trade-off: the headset's microphone doesn't switch on by itself for calls any more. Pick
"Headset Head Unit" for it in System Settings > Sound (or the sound icon), and back to "A2DP"
after. Bluetooth can't play good sound and use the mic at the same time either way.

If the headset ever sounds like a phone call (mono, muffled) and Settings > Sound offers only
"Headset Head Unit", its music link dropped (restarting WirePlumber does this; the installer
reconnects it for you). Disconnect and reconnect the headset, or
`bluetoothctl connect <MAC> 0000110b-0000-1000-8000-00805f9b34fb`.

Undo: `rm ~/.config/pipewire/pipewire-pulse.conf.d/50-kali-looks-switch-on-connect.conf`,
`wpctl settings --save bluetooth.autoswitch-to-headset-profile true`, untick "Raise maximum
volume" in Settings > Sound, then
`systemctl --user restart wireplumber pipewire-pulse`.

# Touchpad: tap to click and pinch to zoom

```bash
extras/touchpad/install.sh     # asks for your password once
```

- **Tap to click**, in every look and on the login screen. libinput's default is off, and
  KDE puts its saved Touchpad setting back at every login (libinput's default when none is
  saved), so this sets both: an Xorg setting
  (`/etc/X11/xorg.conf.d/41-kali-looks-touchpad.conf`) and KDE's own Tap-to-click
  (`touchpadxlibinputrc`) in every look. Where you've set Tap-to-click yourself in System
  Settings > Touchpad, it's left as you set it. Xfce keeps its own setting (Mouse and
  Touchpad).
- **Pinch to zoom** magnifies the whole screen around the pointer, like Windows Magnifier (KWin's Zoom effect, Meta+= / Meta+- / Meta+0); pinch back to go back to normal. In the Xfce look it zooms the app instead (Ctrl + / Ctrl -). KWin on X11 has no touchpad gestures, so [Touchégg](https://github.com/JoseExposito/touchegg)
  2.0.18 (the release .deb, checked by SHA-256) runs `kali-looks-pinch in/out` (in `~/.local/bin`) for each step of a two-finger pinch.
  Its settings are in `touchegg.conf` (installed to `~/.config/touchegg/` in every look).
  It runs as `touchegg.service` (the part that reads the touchpad) plus a small client at
  login, which shows up in Startup Apps & Services as Touchégg.

Undo: `sudo rm /etc/X11/xorg.conf.d/41-kali-looks-touchpad.conf && sudo apt remove touchegg`,
and turn Tap-to-click off in System Settings > Touchpad.

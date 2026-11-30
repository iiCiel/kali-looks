# Touchpad and touch screen

```bash
extras/touchpad/install.sh     # asks for your password once; the touch screen changes at your next login
```

- **Tap to click**, in every look and on the login screen. libinput's default is off, and
  KDE puts its saved Touchpad setting back at every login (libinput's default when none is
  saved), so this sets both: an Xorg setting
  (`/etc/X11/xorg.conf.d/41-kali-looks-touchpad.conf`) and KDE's own Tap-to-click
  (`touchpadxlibinputrc`) in every look. Where you've set Tap-to-click yourself in System
  Settings > Touchpad, it's left as you set it. Xfce keeps its own setting (Mouse and
  Touchpad).
- **Pinch to zoom** magnifies the whole screen around the pointer, like Windows Magnifier
  (KWin's Zoom effect, Meta+= / Meta+- / Meta+0); pinch back to go back to normal. In the
  Xfce look it zooms the app instead (Ctrl + / Ctrl -). KWin on X11 has no touchpad
  gestures, so [Touchégg](https://github.com/JoseExposito/touchegg) 2.0.18 (the release
  .deb, checked by SHA-256) runs `kali-looks-pinch in/out` (in `~/.local/bin`) for each
  step of a two-finger pinch. Its settings are in `touchegg.conf` (installed to
  `~/.config/touchegg/` in every look). It runs as `touchegg.service` (the part that reads
  the touchpad) plus a small client at login, which shows up in Startup Apps & Services
  as Touchégg.
- **Touch screen**: real touch, like Windows. A Wacom touch screen gets the Wacom driver,
  which treats a finger as a mouse (a swipe selects text instead of scrolling). This hands
  it to libinput instead (`/usr/share/X11/xorg.conf.d/71-kali-looks-touchscreen.conf`,
  read after `70-wacom.conf`), so apps get real touch: swipe to scroll and pinch to zoom in
  Chrome, Firefox and GTK apps, tap to click everywhere. The pen moves to libinput too, so
  the screen ignores your hand while the pen is near it (palm rejection), with pressure,
  tilt, the eraser and the pen buttons as before.
  Firefox gets `MOZ_USE_XINPUT2=1` (`/etc/X11/Xsession.d/90kali-looks-touch`).

Undo: `sudo rm /etc/X11/xorg.conf.d/41-kali-looks-touchpad.conf
/usr/share/X11/xorg.conf.d/71-kali-looks-touchscreen.conf /etc/X11/Xsession.d/90kali-looks-touch
&& sudo apt remove touchegg`, and turn Tap-to-click off in System Settings > Touchpad.

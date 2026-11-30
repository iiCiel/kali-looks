# Tablet mode (2-in-1 laptops) and pen apps

What Windows does on a convertible, for Kali on X11 (Plasma only does it on Wayland):

```bash
extras/tablet/install.sh     # asks for your password once
```

- **The pen and touch screen stay on the laptop's screen.** With an external monitor, X
  spreads them over every screen, so touching the laptop's screen lands somewhere else.
  `kali-looks-tablet` points them at the built-in screen, and again whenever a monitor
  comes or goes.
- **Fold it back into a tablet (or a tent)** and the screen turns with the laptop
  (accelerometer, through iio-sensor-proxy), the pen and touch turn with it, the keyboard
  and touchpad switch off, and the on-screen keyboard (Onboard) comes up when you tap
  into a text box. Unfold it: back to normal.
- **Rotation lock:** `kali-looks-tablet toggle` (or `lock` / `unlock`).
- The hinge's tablet-mode switch is read through a udev rule that lets whoever's logged in
  at the laptop read its switches (`70-kali-looks-tablet-switch.rules`). Without it, the
  screen turns whenever the laptop does.
- It runs at login in every look (`/etc/xdg/autostart/kali-looks-tablet.desktop`).

## Pen apps

All read the pen's pressure (and tilt):

| App | For |
|---|---|
| Rnote (Flathub) | Handwritten notes on endless pages, like Samsung Notes / GoodNotes |
| Xournal++ | Handwritten notes, and writing on PDFs (lecture slides, forms) |
| Krita | Drawing and painting |

Samsung Notes itself needs Windows: the Android app needs Samsung's own Android, so it
doesn't run in Waydroid or emulators, and the Windows app runs on any Windows 10/11 PC.

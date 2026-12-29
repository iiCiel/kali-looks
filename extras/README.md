# Extras

Optional tools that go with kali-looks.

| | What it is | Use it for |
|---|---|---|
| [startup](startup) | Startup Apps & Services: every app that starts at login and every service that starts at boot, each with a switch (like Windows' Settings > Startup apps and Services). In System Settings, the app menu and Xfce's Settings Manager. | Seeing what starts and turning it off. |
| [touchpad](touchpad) | Tap to click, two-finger pinch to magnify the screen, and real touch on the touch screen (swipe to scroll, pinch to zoom), in every look. | Laptops. |
| [tablet](tablet) | Tablet mode for 2-in-1 laptops: the screen turns with the laptop, keyboard off and on-screen keyboard when folded, pen and touch kept on the laptop's screen; Rnote, Xournal++ and Krita for the pen. | Convertibles with a pen. |
| [amdgpu](amdgpu) | Stops the freeze when an external monitor is unplugged on AMD Ryzen AI laptops (driver hang in the display firmware), by turning off the panel's self-refresh. Takes effect after a reboot. | AMD laptops you plug into a monitor. |
| [screens](screens) | Screens never overlap: after a resolution change, layouts KDE saved for other monitors are put side by side by themselves, so no second menu bar and no half-size maximized windows. | Anyone who plugs in different monitors. |
| [audio](audio) | A Bluetooth headset becomes the sound output as soon as it connects, and the volume keys go all the way up on it, with a boost up to 150%. | Bluetooth headsets and speakers. |
| [linoffice](linoffice) | Microsoft Office from LinOffice on every screen: Word or Excel dragged to another monitor stays there instead of jumping back (FreeRDP `/multimon`). `--one-screen` keeps Office on the primary screen if that turns windows black. | Office with more than one monitor. |
| [packettracer](packettracer) | Cisco Packet Tracer's files: `.pkt` is Packet Tracer's (not Wireshark's), Packet Tracer's own file icons, double-click opens them. | After installing Packet Tracer. |
| [fingerprint](fingerprint) | Log in by touching the fingerprint reader (login screen and KDE lock screen). | Laptops with a supported reader. |
| [desktop2](desktop2) | An exact copy of your own desktop on a second screen (Ctrl+Alt+F8), opened and closed from the macOS Tahoe Control Center. Erased when you close it. | Trying settings, installs, labs. Not for untrusted files: it has your real logins and is online. |
| [blackscreen](blackscreen) | A **Blackout** button in the macOS Tahoe Control Center: pure black on every screen until a click or key (moving the mouse doesn't wake it); the laptop won't sleep or auto-lock while it's up. | OLED screens left on overnight while a job runs. |
| [chatgpt-tray](chatgpt-tray) | The ChatGPT app's menu bar icon: its logo in white instead of a blank white square. | After installing the ChatGPT desktop app (codex-desktop-linux). |
| [crd](crd) | Chrome Remote Desktop that shows your real screen when you're logged in at the laptop (a separate Xfce desktop at the login screen), kept after CRD updates, with the speakers and mic fixed after login. | Reaching the laptop from another computer or your phone. |
| [ctfmac](ctfmac) | A Kali desktop in Docker, in your browser, with the macOS (Xfce) look, the Claude app and Claude Code. None of your logins are in it. Erased when you close it. | CTFs and anything untrusted. |

```bash
cd kali-looks
extras/startup/install.sh
extras/touchpad/install.sh
extras/tablet/install.sh
extras/amdgpu/install.sh      # AMD laptops only; reboot after
extras/screens/install.sh
extras/audio/install.sh
extras/linoffice/install.sh   # after installing LinOffice; --one-screen if Office goes black
extras/packettracer/install.sh   # after installing Packet Tracer
extras/fingerprint/install.sh   # saves a finger: touch the reader when it asks
extras/desktop2/install.sh    # after `looks setup macos` if you want the Control Center button
extras/blackscreen/install.sh  # after `looks setup macos`: Control Center → Blackout
extras/chatgpt-tray/install.sh  # after installing the ChatGPT app; then quit and reopen it
extras/crd/install.sh         # then register the laptop: see extras/crd/README.md
extras/ctfmac/install.sh      # needs Docker and the Claude app installed (its apt key is reused)
```

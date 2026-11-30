# Extras

Optional tools that go with kali-looks.

| | What it is | Use it for |
|---|---|---|
| [startup](startup) | Startup Apps & Services: every app that starts at login and every service that starts at boot, each with a switch (like Windows' Settings > Startup apps and Services). In System Settings, the app menu and Xfce's Settings Manager. | Seeing what starts and turning it off. |
| [touchpad](touchpad) | Tap to click and two-finger pinch to zoom, in every look. | Laptops. |
| [desktop2](desktop2) | An exact copy of your own desktop on a second screen (Ctrl+Alt+F8), opened and closed from the macOS Tahoe Control Center. Erased when you close it. | Trying settings, installs, labs. Not for untrusted files: it has your real logins and is online. |
| [ctfmac](ctfmac) | A Kali desktop in Docker, in your browser, with the macOS (Xfce) look, the Claude app and Claude Code. None of your logins are in it. Erased when you close it. | CTFs and anything untrusted. |

```bash
cd kali-looks
extras/startup/install.sh
extras/touchpad/install.sh
extras/desktop2/install.sh    # after `looks setup macos` if you want the Control Center button
extras/ctfmac/install.sh      # needs Docker and the Claude app installed (its apt key is reused)
```

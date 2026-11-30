# Extras: throwaway desktops

Two optional tools that go with kali-looks. Both are erased when you close them.

| | What it is | Use it for |
|---|---|---|
| [desktop2](desktop2) | An exact copy of your own desktop on a second screen (Ctrl+Alt+F8), opened and closed from the macOS Tahoe Control Center. | Trying settings, installs, labs. Not for untrusted files: it has your real logins and is online. |
| [ctfmac](ctfmac) | A Kali desktop in Docker, in your browser, with the macOS (Xfce) look, the Claude app and Claude Code. None of your logins are in it. | CTFs and anything untrusted. |

```bash
cd kali-looks
extras/desktop2/install.sh    # after `looks setup macos` if you want the Control Center button
extras/ctfmac/install.sh      # needs Docker and the Claude app installed (its apt key is reused)
```

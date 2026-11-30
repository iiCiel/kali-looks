# ctfmac

A throwaway Kali desktop for CTFs and anything untrusted: Kasm's Kali desktop with the
kali-looks macOS (Xfce) look, the Claude app and Claude Code. None of your own logins are in it.

- **Install:** `./install.sh` (adds the `ctfmac` command, builds the image if needed; ~10 min, ~13 GB)
- **Run:** `ctfmac` → open https://localhost:6901 (user `kasm_user`, password `ctfctf`)
- **Close:** Ctrl+C in that terminal. Everything is wiped except `~/ctf-loot` (= `~/loot` inside).
- `kasm-user` has passwordless sudo inside the box (the box only).
- Rebuild from scratch (e.g. after kali-looks changes): `./build.sh`

## How the image is made (`build.sh`)
1. Starts `kasmweb/kali-rolling-desktop:1.18.0` and, inside its live desktop:
   sudo, QTerminal, a Firefox profile, then `looks/xfce/install.sh --no-login --no-boot-splash -y`
   from github.com/iiCiel/kali-looks.
2. picom switched to `xrender`, no vsync, no blur (no GPU in Docker; glx froze the screen).
3. Claude app from Anthropic's apt repo (signing key reused from this computer's Claude install),
   wrapped with `--no-sandbox` (Chromium's sandbox can't start in Docker), plus an unlocked empty
   keyring so it never asks for a keyring password.
4. Claude Code via the official installer; Claude pinned in the Dock.
5. `docker commit` → `ctfmac:base`, then this `Dockerfile` on top → `ctfmac:latest`
   (clears any Claude login/device ID and X lock files).

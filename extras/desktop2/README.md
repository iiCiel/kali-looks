# Desktop 2

A throwaway copy of your own desktop (same apps, files, look and logins) on a second screen.
Everything changed inside it is deleted when it closes. Nothing runs while it's closed.

- **Install:** `./install.sh` as yourself (one password popup).
- **Open / close:** Control Center → **Desktop 2** (password popup). Or `desktop2` / `desktop2 stop`.
- **Switch:** Ctrl+Alt+F8 = Desktop 2, Ctrl+Alt+F7 = your real desktop.
- **Inside Desktop 2:** the same button, or logging out, closes it.
- **Keep a file:** right-click it in Desktop 2 → **Keep on Real Desktop** (or `desktop2-keep FILE`). It's copied to your real Desktop; if a file there has the same name, the copy gets " (from Desktop 2)" added.
- Apps that keep saved logins ask once for your login password (to unlock the keyring).
- If you open the Claude app inside Desktop 2, it takes over this computer's link to Claude
  until Desktop 2 closes. Claude doesn't open there on its own.
- **Not for untrusted CTF files:** it has your real logins and is online. Use `ctfmac` for those.

## Files
| File | Installed to |
|---|---|
| `desktop2` | `~/.local/bin/desktop2` (the command) |
| `desktop2-root` | `/usr/local/sbin/desktop2-root` (root part, run through pkexec) |
| `inside` | `/usr/local/lib/desktop2/inside` (starts the desktop inside the copy) |
| `desktop2-keep`, `desktop2-keep.servicemenu` | `/usr/local/lib/desktop2/`, put into the copy at start (the "Keep on Real Desktop" right-click item) |
| `local.desktop2.policy` | `/usr/share/polkit-1/actions/` (the password popup) |
| `desktop2.desktop.in` | `~/.local/share/applications/desktop2.desktop` (app menu / Spotlight) |
| `patch-controlcenter-desktop2.py` + `mttkde-control-desktop2.svg` | the Control Center button |

`looks setup macos` rebuilds the Control Center without the button. Put it back with
`python3 patch-controlcenter-desktop2.py && systemctl --user restart plasma-plasmashell`
(or just run `./install.sh` again).

## How it works
- A sparse scratch disk (`/var/lib/desktop2/scratch.img`, its own ext4 filesystem) is created and mounted.
- `/` (and `/home` if it's its own partition) are copied with overlayfs: the real files are the read-only
  bottom layer, every change goes to the scratch disk. All mounts live in a private mount namespace,
  so the real desktop never sees them.
- The desktop runs in a `systemd-nspawn` container as you, on its own Xorg on vt8, with the GPU,
  sound and the system D-Bus passed through. It starts with the look you're in (macos, winxp, win7, xfce).
- Closing (button, `desktop2 stop`, or logging out) stops it, unmounts everything and deletes the scratch
  disk. A crash or power cut is cleaned up the next time it starts.
- Log: `/run/desktop2/log`.

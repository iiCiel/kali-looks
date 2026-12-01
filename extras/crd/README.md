# Chrome Remote Desktop

Google's Chrome Remote Desktop, set up so connecting shows the laptop's **real screen**, as it does on Windows.

- **Logged in at the laptop:** you see and control your actual desktop, in whichever look you're in.
- **At the login screen or just rebooted:** Linux CRD can't show the login screen, so it opens a separate Xfce desktop with your own settings. When you log in at the laptop, it switches to your real screen.

```bash
extras/crd/install.sh
```

It asks for your password once. Then register the laptop with your Google account (the script prints this too):

1. Open https://remotedesktop.google.com/headless, click **Begin**, **Next**, **Authorize**.
2. Copy the **Debian Linux** command. Change `--name=$(hostname)` to a name your other computers don't use, e.g. `--name="Ciel Kali"`.
3. Run it in a terminal on the laptop and pick a PIN of 6+ digits.

What it installs:

- `chrome-remote-desktop` from Google's apt repository, and you in its group.
- `kali-crd-mirror` (`/usr/local/libexec`): patches CRD's `shared_lib.py` to show the screen you're logged in on instead of starting its own. An apt hook (`/etc/apt/apt.conf.d/99kali-crd-mirror`) puts the patch back after CRD updates; if a CRD update changes the code it patches, it leaves CRD alone (separate desktop) and logs why (`journalctl -t kali-crd-mirror`).
- `~/.chrome-remote-desktop-session`: the separate desktop is your own Xfce.
- `kali-looks-audio-after-login` (user service for everyone, `/etc/systemd/user`): CRD starts your sound at boot, before you log in, and the laptop's speakers and mic then don't show up ("Dummy Output", "no microphone found"). This restarts WirePlumber once you're logged in.

Turn the mirroring off without uninstalling: `touch ~/.config/chrome-remote-desktop/no-mirror` and restart `chrome-remote-desktop@$USER`.

With CRD installed, Plasma counts CRD's session as your main one: run `looks desktop-rights` so the brightness keys, Wi-Fi and Turn Off keep working at the laptop (see the main README).

If the screens flicker or change resolution when you connect, turn off **Resize desktop to fit** in the CRD side panel on the computer you connect from.

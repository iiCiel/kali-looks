# Fingerprint login

Log in by touching the fingerprint reader, like Windows Hello. For readers libfprint
supports (lola's Elan `04f3:0c98` is: Elan MOC Sensors). Check yours with `lsusb` against
[the supported list](https://fprint.freedesktop.org/supported-devices.html).

```bash
extras/fingerprint/install.sh          # asks for your password, then saves a finger
extras/fingerprint/install.sh remove   # back to password only
```

- **Login screen (LightDM):** the password box is there right away and the reader listens
  at the same time: touch it or type your password, whichever comes first. A finger that
  doesn't match is ignored (after 5 misses the reader stops until the next try); the
  password box always works. This is `pam_kalilooks_fingerprint.so`, a small PAM module
  built by the installer. The stock `pam_fprintd` asks for the finger first and shows the
  password box only after a timeout; `pam-fprint-grosshack` does both at once but sends
  messages while the password box is open, which LightDM's one-question-at-a-time
  conversation can mix up (a message's reply read as your password). This one sends only
  the password question and runs `fprintd-verify` beside it.
- **Locked out?** Ctrl+Alt+F3, log in with your password, then
  `sudo sed -i '/kali-looks: fingerprint login/d' /etc/pam.d/lightdm` and
  `sudo systemctl restart lightdm`.
- **KDE lock screen:** finger or password, whichever you use first (Plasma's own
  `kde-fingerprint`).
- **sudo and admin prompts stay password-only.** Debian turns fingerprint on for every
  password prompt, but then each one waits up to 10 s for a finger before it takes the
  password, including the lock screen's password box. The installer turns that off and
  adds the finger to the login screen only.
- **Your keyring:** logging in with a finger doesn't unlock the login keyring (it's
  locked with your password), so the first app that needs a saved secret (Chrome, the
  Claude app...) asks for your password once. Log in with the password to skip that.
- **More fingers / remove:** System Settings > Users > Configure Fingerprint
  Authentication, or `fprintd-enroll -f left-index-finger`, `fprintd-delete $USER`.

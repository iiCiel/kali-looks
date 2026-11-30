# Fingerprint login

Log in by touching the fingerprint reader, like Windows Hello. For readers libfprint
supports (lola's Elan `04f3:0c98` is: Elan MOC Sensors). Check yours with `lsusb` against
[the supported list](https://fprint.freedesktop.org/supported-devices.html).

```bash
extras/fingerprint/install.sh          # asks for your password, then saves a finger
extras/fingerprint/install.sh remove   # back to password only
```

- **Login screen (LightDM):** pick your name and touch the reader. To type the password
  instead, wait 10 seconds (or miss 3 times) and the password box comes up.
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

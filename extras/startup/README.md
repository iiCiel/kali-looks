# Startup Apps & Services

Windows' **Settings > Apps > Startup** and **Services**, for Kali: every app that starts
when you log in and every service that starts at boot, each with a switch.

```bash
extras/startup/install.sh      # asks for your password once
startup-settings               # or System Settings > System > Startup Apps & Services
```

It's also in the app menu, in Xfce's Settings Manager, and in Plasma's System Settings in
every KDE look (System, next to Autostart).

## Startup apps

The apps that start by themselves when you log in, with a switch, the program's publisher
(from its package), and its **startup impact**: the CPU time and disk reads of its first
minute after login, measured at each login and graded with Microsoft's rules (Low: under
300 ms CPU and 292 KB read; Medium: under 1 s and 3 MB; High: more). Apps turned off show
"No impact"; apps not measured yet show "Not measured" until your next login.

- Each look has its own startup apps (its own `~/.config`). **Change it in: Every look**
  (the default) changes the app in every look it starts in; parts of a look's own desktop
  are only ever changed from inside that look.
- Turning an app off writes `Hidden=true` into your own copy in `~/.config/autostart`,
  like Xfce's Session and Startup does. Plasma, Xfce and systemd's autostart generator all
  honour it. Turning it back on removes that note (or, for entries kali-looks keeps to one
  look, writes a copy that runs, so kali-looks leaves it alone).
- **Show parts of the desktop** lists what the desktop itself starts (Plasma, password
  prompts, shortcuts, the look's own helpers). Best left on; turning one off asks first.
- **Add an app…** starts any installed app at login. Right-click an app for its file,
  properties, or (for apps you added) to remove it.

## Services

Like Windows' Services: Name, Description, Status, Startup Type, Log On As. **Startup
services** (the default) shows the ones that start at boot or when something needs them;
**All services** shows every one. **Hide system services** (like msconfig's "Hide all
Microsoft services") hides what Kali and the desktop need to run.

| Startup type | What it means here |
|---|---|
| Automatic | starts at boot: enabled, or pulled in at boot by an enabled socket that binds it (`nordvpnd.socket` has `BindsTo=nordvpnd.service`). Setting such a service to Manual gives that socket a copy in `/etc/systemd/system` without the binding line, so it starts the service only when something uses it (opening NordVPN); Automatic removes the copy |
| Manual (Trigger Start) | starts when something needs it (an enabled socket, timer or path, like `nordvpnd.socket` or `docker.socket`) |
| Manual | starts only when you or another service start it |
| Disabled | masked: never starts. Its sockets/timers are switched off too, and put back if you set it to Manual or Automatic again |

Double-click a service for its properties (path, unit file, what starts it, startup type,
Start/Stop/Restart). Your own (user) services change without a password; system services
go through `/usr/local/sbin/kali-looks-startup-root` with your password (kept a few
minutes). It refuses to stop or turn off what the laptop needs to boot or log in (D-Bus,
systemd's own services, the login screen...).

## Files

| File | Installed as |
|---|---|
| `startup-settings` | `~/.local/bin/startup-settings` (the window; `--list`, `--app ID on/off`, `--measure`) |
| `startup-settings.desktop.in` | `~/.local/share/applications/` and `~/.local/share/plasma/systemsettings/externalmodules/` |
| `kali-looks-startup-root`, `local.kali-looks.startup.policy` | `/usr/local/sbin/`, `/usr/share/polkit-1/actions/` |
| `startup-measure.desktop` | `/etc/xdg/autostart/kali-looks-startup-measure.desktop` (measures startup impact at login) |

# kali-looks

Dress your normal Kali (Xfce) desktop as **macOS**, and pick **macOS Tahoe**, **Windows XP** or **Windows 7** at the login screen next to it. Each of those three is its own login session with its own settings, built on the most faithful replica that exists for it. Built on Kali Linux (Xfce 4.20, Plasma 6.7, X11).

```bash
git clone https://github.com/iiCiel/kali-looks.git
cd kali-looks
./looks.sh install          # puts the `looks` command in ~/.local/bin

looks setup xfce            # macOS for your normal Kali desktop (run it inside Xfce)
looks setup macos           # each takes a few minutes and asks for your password
looks setup winxp
looks setup win7            # compiles AeroThemePlasma the first time (10-30 min)
looks sessions              # puts them on the login screen
```

Then log out and choose a look from the login screen's session menu. It lists exactly four: **Xfce Session** (your own desktop, macOS for Xfce), **macOS Tahoe**, **Windows XP** and **Windows 7**. To change looks later, open **Switch Look** from any of them (or run `looks switch`): it logs you out with the next look preselected.

| macOS (Xfce) | macOS Tahoe | Windows XP | Windows 7 |
|---|---|---|---|
| ![macOS look for Xfce](looks/xfce/screenshots/desktop-light.jpg) | ![macOS Tahoe look](screenshots/macos.jpg) | ![Windows XP look](screenshots/winxp.jpg) | ![Windows 7 look](screenshots/win7.jpg) |

### Updating

```bash
cd kali-looks && git pull
looks setup macos           # again for each look whose folder (looks/<name>) changed
looks sessions              # login screen changes
```

Running a look's setup again installs it with the new changes; the macOS Tahoe Dock is compiled during `looks setup macos`, so Dock changes arrive that way. Changes to the shortcuts and the session hook (`lib/`) apply at your next login on their own.

## The looks

kali-looks doesn't draw its own imitation. It installs the best existing project for each look, at a pinned, tested version, into that look's session only.

| Look | Built on | What you get |
|---|---|---|
| **macOS (Xfce)** | [looks/xfce](looks/xfce) (formerly cupertino-xfce), with [WhiteSur](https://github.com/vinceliuice/WhiteSur-gtk-theme) by Vince Liuice and [Plank Reloaded](https://github.com/zquestz/plank-reloaded) | Your normal Kali desktop as macOS: global menu bar, Control Center, magnifying dock, Spotlight, Launchpad, Mission Control, light and dark mode, blur and rounded corners, Mac shortcuts, login screen and boot splash. It has no session of its own and installs into your own Xfce settings; `looks remove xfce` puts them back. Options and details: [looks/xfce/README.md](looks/xfce/README.md) |
| **macOS Tahoe** | [macOS Tahoe Shell for KDE](https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde) by Lester Cordero Murillo and contributors | Menu bar with the app's own menus, Control Center, Liquid Glass dock with magnification, Launchpad, Spotlight-style search, SF Pro, Tahoe icons, cursors, sounds and wallpapers, rounded windows with traffic-light buttons. kali-looks adds what a real Tahoe Mac has on top: the menu bar on every screen with Battery, Wi-Fi, Spotlight, Control Center and the clock, Finder's full menu, light app colors, and the Tahoe wallpaper on the desktop and lock screen. The Control Center opens on press, has a one-click Night Shift control (also under Display), and no longer freezes the screen while it animates. The Dock works like a Mac's: every running app keeps its icon and a dot even with no window open (Discord or Steam closed to the menu bar), right-click → **Quit** ends the whole app, and your three most recent apps sit between the dividers. Right-click a recent app for **Keep in Dock**, **Remove from Dock** or **Show Suggested and Recent Apps in Dock** (turns the section off; right-click the divider to turn it back on). A **My Apps** folder in Launchpad and the app menu keeps your own apps apart from Kali's tools; any app you install later (apt, a .deb, Flatpak) goes in it on its own. **Desktop widgets** as on a Mac: the Tahoe Shell's own widget pack (Calendar, Clocks, World Clocks, Weather, Music, Timer, Photos) plus a **Reminders** to-do widget, full color on a clear desktop and glass while windows are open (right-click any widget → **Widget Style** for always **Solid** or always **Glass**). Right-click the desktop → **Edit Widgets…** to add more. ⇧⌘3 / ⇧⌘4 / ⇧⌘5 screenshots work with a menu open, as on a Mac |
| **Windows XP** | [XPlasma Plus](https://github.com/ergosteur/XPlasma-Plus), a fork of hotsocket's [XPlasma](https://tangled.org/hotsocket.fyi/xplasma) | Renders XP's real Luna visual style: Start menu, taskbar and tray, window borders, Qt and GTK controls, Tahoma, XP icons, pointers and sounds, Bliss, XP logout dialogs and lock screen. Links open in its Internet Explorer 6, with 2008's YouTube ([CustomTube](https://addons.mozilla.org/firefox/addon/customtube/) plus kali-looks' fixes: 2008's player controls, "From:" and "Views:" under related videos) and Google from XP's last years ([Gplex](https://greasyfork.org/scripts/492193), installed once by hand: see CLAUDE.md) |
| **Windows 7** | [AeroThemePlasma](https://github.com/aeroshell-desktop/aerothemeplasma) by the AeroShell project | Aero glass, Superbar, Start orb and menu, Aero Peek and Snap, Windows 7 frames, icons, cursors, sounds, Segoe UI |

Left out of the session looks on purpose, because they'd reach outside the look's own session: Firefox theming, login-screen themes (Kali uses LightDM) and boot splashes. The Xfce look does theme those, since it's your main desktop (skip them with `looks setup xfce --no-firefox --no-login --no-boot-splash`).

## Keyboard shortcuts

Each look gets its own system's keys. On a PC keyboard, ⌘ Cmd is the Windows key.

| | macOS Tahoe | Windows XP and Windows 7 |
|---|---|---|
| Screenshot tool | ⌘ Shift 5, or Print Screen | Win+Shift+S, or Print Screen |
| Whole screen | ⌘ Shift 3, or Shift+Print Screen | Shift+Print Screen |
| An area | ⌘ Shift 4, or Win+Shift+Print Screen | Win+Shift+Print Screen |
| Active window | Win+Print Screen | Win+Print Screen |
| See and end running apps | Ctrl+Esc (Activity Monitor) | Ctrl+Shift+Esc (Task Manager) |
| Close a window | Alt+F4 | Alt+F4 |
| Force quit (then click the window) | Win+Ctrl+Esc | Win+Ctrl+Esc |

The laptop's own keys work in every look too: volume, mute, mic mute, media and brightness, plus KDE's usual Alt+Tab, Show Desktop, window snapping and Lock (Win+L).

A look's setup leaves KDE's global shortcuts switched off, so kali-looks turns KDE's defaults back on once per look (and again after each `looks setup`), and fills in the keys above before every login. It skips a key another action already uses, and the macOS look keeps two off on purpose: the Windows key alone opens nothing, and Win+Q isn't KDE's Activities (⌘Q quits apps on a Mac). After that it only writes shortcuts that are missing or off, so one you change in System Settings stays yours. The Xfce look has its own Mac shortcuts ([looks/xfce/README.md](looks/xfce/README.md)).

If the brightness keys do nothing while Chrome Remote Desktop is installed, run `looks desktop-rights` (see below).

## Good to know

- **Which apps are running.** In macOS Tahoe, a dot under a Dock icon means the app is running; no dot means it's only pinned or recent. Apps that keep running with no window also show an icon at the right of the menu bar. Ctrl+Esc (Ctrl+Shift+Esc in the Windows looks) lists everything.
- **Every login starts empty.** The KDE looks don't reopen the apps that were running when you logged out (KDE's *Start with an empty session*). kali-looks sets this before every login, so changing it in System Settings doesn't stick.
- **Closing a window isn't quitting.** Apps like Discord, Steam or Claude keep running in the background when you close their window. Quit them from the Dock (macOS Tahoe) or their menu-bar icon.
- **Main screen with several monitors.** System Settings → Display Configuration → **Change Screen Priorities…**, then drag the screen you want first (Plasma 6 has no "primary" checkbox). In macOS Tahoe the Dock follows it: it always sits on the screen that's first there, also after a screen is plugged in.
- **Sleep when plugged in.** System Settings → Power Management → **On AC Power** → *Suspend session* (and *Turn off screen*). Screen Locking only sets when the lock screen comes on.
- **Desktop widgets (macOS Tahoe).** Your first Tahoe login puts Reminders, Calendar and a clock at the top left. Right-click the desktop → **Edit Widgets…** opens the widget gallery, as on a Mac: search, the apps on the left, each widget in the sizes it comes in; click one to add it, or drag it where you want it, then **Done**. Right-click a widget for **Small / Medium / Large**, **Widget Style** (**Automatic**: solid on a clear desktop, glass while a window is open; or always **Solid** or always **Glass**, for every widget at once), **Edit "Reminders"…** (list name and color, glass settings) or **Remove Widget**. In Reminders, click **+** (or the empty space under the list) to add one and press Return for the next, click the circle to check one off, click its text to edit it, right-click it to delete it. They're kept in `~/.local/share/kali-looks/reminders.json`, so removing the widget keeps them.
- **English and Arabic keyboards.** Every look has both, and **Alt+Shift** switches between them (as on Windows). In macOS Tahoe the menu bar shows **EN** or **AR** next to the app icons; clicking it switches too. Set once per look, only where the look has no layouts yet, so layouts you pick in its keyboard settings stay yours. Other languages: `KEYBOARD_LAYOUTS=us,ara,fr` in `lib/sessions.sh`.
- **Command Center Focus timer and Claude usage in the menu bar** (macOS Tahoe). While a Focus (Pomodoro) period or break from the [Command Center](https://github.com/iiCiel/command-center) is on, the menu bar shows a ring that fills as it goes (tomato for focus, green for a break) and the time left; click it for Pause / Resume, Skip break, Stop and save, or to open the Command Center. Hidden otherwise; it only reads `~/Projects/command-center/.data/focus.json` (another folder: `CC_DIR`), so nothing runs in the background. Next to Claude's icon, the 5-hour and weekly Claude usage with time left.
- **CPU and RAM in the menu bar** (macOS Tahoe). Beside the Claude usage, how much of each is in use, updated every 2 seconds: amber from 75%, red from 90%. Hover for how much is left; click to open Activity Monitor.
- **No browser-extension nag.** KDE's "Get Plasma Browser Integration" reminder (a globe with dots in the menu bar while Firefox or Chrome runs) is turned off in every KDE look before each login.
- **Skins for macOS Tahoe: Storybook, Adventure Tale, Seasons, Pixel Quest.** Control Center → **Look** (or Launchpad → **Desktop Look**, or `looks skin storybook|adventure|seasons|quest|tahoe`) dresses the Mac desktop as a pastel [Storybook](looks/macos/storybook), an [Adventure Tale](looks/macos/adventure) (parchment and ink, treasure-map icons, a fox explorer on the desktop), [Seasons](looks/macos/seasons) (a cozy valley whose wallpaper follows the time of year) or [Pixel Quest](looks/macos/quest) (16-bit RPG pixel art, treasure-chest folders, a little knight), or puts plain macOS Tahoe back. Wallpapers, colors, icons, window buttons, fonts and the Terminal change together; your files and apps stay as they are.
- **The Mac's own way around (macOS Tahoe).** **⌘Space** (the Windows key is ⌘) opens Spotlight with apps, files, actions and the clipboard; **Ctrl+↑** is Mission Control with the desktops along the top, **Ctrl+↓** shows the front app's windows, **Alt+Tab** switches between apps, **⌥⌘Esc** is Force Quit, **⌃⌘Q** locks. Clicking the clock opens Notification Center. The Apple menu, app menus, Window menu, Dock menus and the desktop's right-click menu read as on a Mac. All of it lives in `looks/macos/` (`mac-details.py` puts it in place before every session) and touches no other look.
- **One wallpaper on every screen.** In macOS Tahoe, a wallpaper you pick on one screen goes on all of them, and every screen draws it again when screens are plugged in or reordered.

## How the sessions stay separate

- `~/.config` becomes a link. Your own settings (Xfce, and every app) live in `~/.local/share/kali-looks/config/base`; each look has its own folder next to it.
- A look's folder holds that look's desktop settings and links back to your own settings for everything else, so Firefox, Chrome, VS Code, Claude and the rest are the same in every session. App folders created while you're in a look move to your own settings automatically.
- A small hook in `~/.xsessionrc` points `~/.config` at the right folder before each session starts. Xfce gets exactly the folder it always had.
- The few desktop settings that live outside `~/.config` (the GTK 2 theme in `~/.gtkrc-2.0` and the default pointer) are swapped the same way, so a look's pointer never shows up in Xfce.
- Sessions that start without `~/.xsessionrc` (Plasma on Wayland, Xfce on Wayland, the plain Plasma session) are hidden from the login screen, since they'd run on whichever look's settings were used last, and so is LightDM's generic Default Xsession. `looks sessions remove` brings them back.
- The macOS Tahoe Dock learns which apps are running from the systemd unit Plasma starts each app in (`looks dock-apps list`), so it sees apps with no window too. An app started from a terminal has no such unit and only shows while it has a window.
- A remote desktop session (Chrome Remote Desktop) always uses your own settings and never moves `~/.config`.
- `looks setup` runs each look's installer inside a hidden session (its own X display and D-Bus), so your screen isn't touched while it installs.
- Every screen of a look, and its lock screen, gets the look's wallpaper, also a screen you plug in later (no Plasma "Next" or Kali blue). `looks wallpaper` fills in any screen that still shows it.
- Desktop portals (which tell apps light or dark, and open file dialogs) restart with each look's settings.
- `looks reset <look>` starts a look over from scratch (the old settings are kept in a backup). `looks sessions remove` turns `~/.config` back into a plain folder.

## With Chrome Remote Desktop installed

Chrome Remote Desktop starts its own desktop at boot, and the system then counts it, not the laptop, as your main session. Plasma's parts are judged by that session, so they act as if you weren't at the computer: the network icon and Turn Off ask for an admin password, the brightness keys do nothing, and power modes, the lid and "don't sleep while a video plays" are refused (66 permissions in all on a Kali Plasma install).

`looks desktop-rights` installs a polkit rule: while you're logged in at the laptop, your desktop gets exactly what someone at the laptop gets, action by action (no password where that needs none, the admin's where that needs the admin's). When you're only connected remotely, it keeps just the everyday few: turn off, restart and sleep; network and Wi-Fi; USB drives; brightness. `looks desktop-rights remove` takes it out.

## Fewer password prompts (optional)

`looks auth` installs a polkit rule: after you type your password once, admin prompts from your desktop are skipped for 30 minutes (`looks auth 120` makes it 2 hours; up to 720 minutes). It covers any `pkexec` prompt, not only kali-looks, so leave it off on a machine you share. The window only opens or extends when you type your password, never on its own, and it ends at reboot. `looks auth remove` takes it out.

## Windows 7: read this first

AeroThemePlasma is a deep modification of Plasma, not a theme:

- It's compiled from source and installs into `/usr`, including its **own build of `libplasma`** that replaces Kali's.
- When a Kali update upgrades Plasma, the Windows 7 session stops working until you run `looks rebuild win7`.
- `looks remove win7` deletes everything it installed and reinstalls the Kali packages it replaced.
- Segoe UI comes from your own Windows install if the computer has one (read-only); otherwise Microsoft's open-licence stand-in, Selawik.
- The wallpaper is an original Aero-style one. To use another, save it as `~/.local/share/kali-looks/win7-wallpaper.jpg` and run `looks setup win7`.

## Extras: throwaway desktops

Optional, in [extras](extras): **Desktop 2**, a copy of your own desktop on a second screen that's erased when you close it (a Control Center button opens and closes it), **Blackout**, a Control Center button that turns every screen pure black for OLED panels left on overnight, and **ctfmac**, a throwaway Kali desktop in Docker with the macOS look for CTFs and untrusted files. `extras/desktop2/install.sh` and `extras/ctfmac/install.sh` set them up.

## Credits and licences

kali-looks itself is MIT, including looks/xfce and its wallpapers, boot splash, dock themes and Control Center. The projects it installs keep their own licences and credits:
- WhiteSur GTK and Firefox themes: MIT; WhiteSur icons and cursors: GPL-3.0; Plank Reloaded: GPL-3.0 / LGPL-2.1 (more in [looks/xfce/README.md](looks/xfce/README.md#credits))
- macOS Tahoe Shell for KDE: GPL-3.0
- XPlasma Plus / XPlasma: GPL-3.0. Its XP artwork, fonts and sounds are Microsoft's and are downloaded from XPlasma Plus' release, not from this repository.
- AeroThemePlasma: AGPL-3.0
- Selawik: SIL Open Font License

macOS and Windows are trademarks of Apple and Microsoft. This project isn't affiliated with either.

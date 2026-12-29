# Setting up a laptop from this repo (for Claude)

When someone points you at this repo to set up their Kali laptop, do all of this, in order,
and check each part works before moving on. Run everything as the normal user; scripts ask
for the password themselves (pkexec / sudo popups) when they need root.

1. **Clone:** `git clone https://github.com/iiCiel/kali-looks.git ~/kali-looks && cd ~/kali-looks && ./looks.sh install`
2. **Desktop looks** (from a terminal inside the Xfce session):
   `looks setup xfce`, `looks setup macos`, `looks setup winxp`, `looks setup win7`, then `looks sessions`.
   Each takes a few minutes; win7 compiles for 10–30 min. Then log out and pick a look at the login screen.
   Test (macOS Tahoe): Reminders, Calendar and a clock sit at the desktop's top left; right-click the desktop
   shows **Edit Widgets…**; in Reminders, + adds one and the circle checks it off; right-click a widget →
   **Widget Style → Solid** turns them all solid. Right-click anything, then ⇧⌘3: the screenshot shows the menu.
   Control Center → **Look** opens Desktop Look (five looks); picking Adventure Tale changes the wallpaper,
   icons and window buttons in about ten seconds, and macOS Tahoe puts the plain look back. With Seasons
   on, `systemctl --user list-timers` shows kali-looks-skin-season.timer.
   System Settings → Display → Global scale: Apply 125% and the menu bar, Dock and window frames grow
   in a few seconds without logging out (open apps when they're next opened; 100% puts it back). To make
   everything smaller than 100%, raise the Resolution instead.
   Windows XP's Internet Explorer: after the first XP login, open
   https://greasyfork.org/scripts/492193 in it and click **Install** (Violentmonkey asks; this is Gplex,
   Google's old look). Then on www.google.com/gplex set Layout **Late 2011-Early 2012** and Gplex Settings
   button **Show on hover**. Test: google.com has the old logo and grey link bar; youtube.com has 2008's tabs.
3. **Touchpad, touch screen, fingerprint and Startup Apps & Services:** `extras/touchpad/install.sh`,
   `extras/tablet/install.sh` (2-in-1 laptops), `extras/fingerprint/install.sh` (the person touches the reader to save a finger; skip if `lsusb`
   shows no reader libfprint supports) and `extras/startup/install.sh`. Then log out and in. Test:
   tapping the touchpad clicks, a two-finger pinch magnifies the screen, swiping the touch screen
   scrolls a web page, the login screen takes a finger, and `startup-settings` opens (also System
   Settings > System > Startup Apps & Services).
   Bluetooth audio: `extras/audio/install.sh` (Test: connecting a headset makes it the output,
   and the volume-up key goes past 100%, up to 150%).
   Screens: `extras/screens/install.sh` (Test: `kali-looks-screens --check` says all side by side,
   and with a monitor plugged in only one menu bar shows on it).
   AMD graphics (`lspci | grep -i vga` shows AMD): `extras/amdgpu/install.sh`, then reboot. Test:
   `cat /sys/module/amdgpu/parameters/dcdebugmask` prints 1552, and unplugging an external monitor
   doesn't freeze the laptop.
   If LinOffice is installed: `extras/linoffice/install.sh` (Test: open a .docx, drag Word to
   another screen and let go; it stays there. Black Office windows → `extras/linoffice/install.sh --one-screen`).
   If the ChatGPT desktop app is installed (`/opt/codex-desktop`): `extras/chatgpt-tray/install.sh`,
   then quit and reopen ChatGPT (Test: its menu bar icon is the white ChatGPT logo, not a white square).
   If Cisco Packet Tracer is installed: `extras/packettracer/install.sh` (Test: a .pkt file shows
   Packet Tracer's own icon (envelope and magnifier) and opens in it).
4. **Desktop 2** (after `looks setup macos`, so its Control Center button gets added):
   `extras/desktop2/install.sh`. Test: Control Center → Desktop 2 opens a copy on Ctrl+Alt+F8;
   clicking the button again closes it and deletes its changes.
   **Blackout** (also after `looks setup macos`): `extras/blackscreen/install.sh`. Test: Control Center →
   Blackout turns every screen pure black; moving the mouse keeps it black, a click or key brings it back.
5. **ctfmac:** needs Docker (`sudo apt install docker.io && sudo usermod -aG docker $USER`, then log
   out and in) and the Claude app (`claude-desktop` from Anthropic's apt repo). Then
   `extras/ctfmac/install.sh` (builds the image, ~10 min, ~13 GB). Test: `ctfmac`, open https://localhost:6901.

Details and troubleshooting: [README.md](README.md), [extras/touchpad](extras/touchpad/README.md),
[extras/fingerprint](extras/fingerprint/README.md), [extras/amdgpu](extras/amdgpu/README.md), [extras/tablet](extras/tablet/README.md),
[extras/screens](extras/screens/README.md), [extras/startup](extras/startup/README.md), [extras/desktop2](extras/desktop2/README.md), [extras/blackscreen](extras/blackscreen/README.md),
[extras/ctfmac](extras/ctfmac/README.md).

**Keeping this repo complete:** any change made to the desktop setup on a laptop goes into this
repo (scripts, patches, configs), so a fresh laptop set up from it ends up the same.

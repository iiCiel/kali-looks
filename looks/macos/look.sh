# shellcheck shell=bash
# shellcheck disable=SC2034  # LOOK_* are read by the looks command
# macOS Tahoe: "macOS Tahoe Shell for KDE" by Lester Cordero Murillo and contributors
# (https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde, GPL-3.0): menu bar
# with global menus and Control Center, Liquid Glass dock, Launchpad, Finder look,
# SF Pro fonts, Tahoe icons/cursors/wallpapers, rounded window corners.
# Its own installer does the work; kali-looks points it at this look's config tree and
# leaves out the parts that would reach outside this session (Firefox, login and boot screens).

LOOK_TITLE="macOS Tahoe"
# Tahoe's own wallpaper package (light/dark picture follows the appearance)
LOOK_WALLPAPER="$HOME/.local/share/wallpapers/MacTahoe/"
# A skin (Desktop Look / `looks skin`: storybook, adventure): its own wallpaper instead
case $(cat "$HOME/.local/share/kali-looks/skin" 2>/dev/null ||
       { [[ -e $HOME/.local/share/kali-looks/storybook-off ]] && echo tahoe || echo storybook; }) in
  storybook) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/StorybookMeadow/" ;;
  adventure) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/AdventureIsland/" ;;
  seasons) case $(date +%m) in
      03|04|05) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/SeasonsSpring/" ;;
      06|07|08) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/SeasonsSummer/" ;;
      09|10|11) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/SeasonsAutumn/" ;;
      *) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/SeasonsWinter/" ;;
    esac ;;
  quest) LOOK_WALLPAPER="$HOME/.local/share/wallpapers/QuestVillage/" ;;
esac
MAC_REPO="https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde.git"
MAC_COMMIT="aa482a96a689694564d0cec22987e35291274afb"   # 0.85.2
MAC_SRC="$SRC_DIR/macos-tahoe"

look_prepare() {
  # qmake6: the Tahoe installer asks it where Qt keeps its plugins and QML (a fresh Kali
  # doesn't have it, and the installer stops at its system check without it)
  need_packages python3-pyqt6 qmake6
  # gcc + libxi-dev: tahoe-finish builds menu-shots (screenshot shortcuts over open menus)
  need_packages gcc libxi-dev
  if [[ -d $MAC_SRC/.git ]] && [[ $(git -C "$MAC_SRC" rev-parse HEAD 2>/dev/null) == "$MAC_COMMIT" ]]; then return 0; fi
  log "Downloading macOS Tahoe Shell for KDE"
  rm -rf "$MAC_SRC"
  git clone -q --filter=blob:none "$MAC_REPO" "$MAC_SRC" || die "Couldn't download it."
  git -C "$MAC_SRC" checkout -q "$MAC_COMMIT" || die "Couldn't check out the tested version."
}

look_setup() {
  # Finder's full menu (Finder, File, Edit, View, Go, Window, Help) in the menu bar
  python3 "$LOOK_DIR/patch-finder-menu.py" "$MAC_SRC" || warn "Couldn't patch the Finder menu"
  # the bold "Finder" menu opens (About Finder, Settings, Empty Trash, Hide, Show All)
  python3 "$LOOK_DIR/patch-finder-app-menu.py" "$MAC_SRC" || warn "Couldn't patch Finder's own menu"
  # Apple menu (About This Mac, App Store, Recent Items, Force Quit), app menus, Window menu
  python3 "$LOOK_DIR/patch-mac-menus.py" "$MAC_SRC" || warn "Couldn't patch the menu bar's menus"
  # menu bar text white over the wallpaper (black over a very light one), as on a Mac
  python3 "$LOOK_DIR/patch-menubar-ink.py" "$MAC_SRC" || warn "Couldn't patch the menu bar colors"
  # Dock icons unchanged under the pointer, names only; menus' shortcuts in Mac symbols
  python3 "$LOOK_DIR/patch-dock-hover.py" "$MAC_SRC" || warn "Couldn't patch the Dock hover"
  # the Dock keeps floating above the edge next to maximized windows (its dots show)
  python3 "$LOOK_DIR/patch-dock-float.py" "$MAC_SRC" || warn "Couldn't patch the Dock's float"
  # maximized windows on a second screen ignore a closed Dock window left behind there
  python3 "$LOOK_DIR/patch-dock-ghost.py" "$MAC_SRC" || warn "Couldn't patch the Dock's ghost windows"
  # Running apps keep a Dock icon, a dot and Quit, windows or not (looks dock-apps)
  python3 "$LOOK_DIR/patch-dock-running.py" "$MAC_SRC" || warn "Couldn't patch the Dock's running apps"
  # a Dock icon's right-click menu as on a Mac (windows, Options, Show All Windows, Hide, Quit)
  python3 "$LOOK_DIR/patch-dock-menu.py" "$MAC_SRC" || warn "Couldn't patch the Dock's menus"
  # Dock magnification as on a Mac: icons near the pointer grow from the Dock's floor
  python3 "$LOOK_DIR/patch-dock-magnify.py" "$MAC_SRC" || warn "Couldn't patch the Dock's magnification"
  python3 "$LOOK_DIR/patch-shortcut-symbols.py" "$MAC_SRC" || warn "Couldn't patch the menu shortcuts"
  # Control Center opens on press, and has Night Shift under Display, as on a Mac
  python3 "$LOOK_DIR/patch-controlcenter.py" "$MAC_SRC" || warn "Couldn't patch the Control Center"
  # battery percentage ("87%") next to the battery icon in the menu bar, as on a Mac
  python3 "$LOOK_DIR/patch-battery-percent.py" "$MAC_SRC" || warn "Couldn't add the battery percentage"
  # right-click or press and hold a Control Center control to open its settings
  python3 "$LOOK_DIR/patch-controlcenter-settings.py" "$MAC_SRC" || warn "Couldn't add settings to the Control Center"
  # its "… Settings" links, Screen Sharing and Screenshot start detached (they died with the popup)
  python3 "$LOOK_DIR/patch-controlcenter-launch.py" "$MAC_SRC" || warn "Couldn't patch the Control Center's links"
  # ... and bring System Settings forward when it was already open, minimized or behind
  python3 "$LOOK_DIR/patch-controlcenter-forward.py" "$MAC_SRC" || warn "Couldn't patch the Control Center's settings links"
  install -Dm755 "$LOOK_DIR/settings-open" "$BIN_DIR/kali-looks-settings"
  # Wi-Fi lists each network once, by its own name (UA-Secure, not "UA-Secure 1")
  python3 "$LOOK_DIR/patch-controlcenter-wifi-names.py" "$MAC_SRC" || warn "Couldn't patch the Wi-Fi names"
  python3 "$LOOK_DIR/patch-controlcenter-screen.py" "$MAC_SRC" || warn "Couldn't keep the Control Center on screen"
  # Wi-Fi: signal bars and Ethernet's icon in the menu bar; right-click Forget This Network
  python3 "$LOOK_DIR/patch-wifi-menu.py" "$MAC_SRC" || warn "Couldn't patch the Wi-Fi menu"
  # the glass effect stops stalling the screen while popups animate (volume slider, opening)
  python3 "$LOOK_DIR/patch-glass-speed.py" "$MAC_SRC" || warn "Couldn't patch the glass effect's speed"
  # Launchpad tabs: My Apps right after Favorites, Kali's numbered folders under one "Kali Tools" tab
  python3 "$LOOK_DIR/patch-launcher-tabs.py" "$MAC_SRC" || warn "Couldn't patch the Launchpad tabs"
  # Launchpad: a name cut short shows whole on hover; right-click > Remove from Launchpad
  python3 "$LOOK_DIR/patch-launcher-hide.py" "$MAC_SRC" || warn "Couldn't patch the Launchpad's hover and remove"
  install -Dm755 "$LOOK_DIR/launchpad-hide" "$BIN_DIR/kali-looks-launchpad-hide"
  log "Installing macOS Tahoe into its session (asks for your password; takes a few minutes)"
  # shellcheck disable=SC2016
  look_root env MTTKDE_NO_CONFIRM=1 MAC_TAHOE_NO_UPDATE_CHECK=true MTTKDE_NO_GRUB_MODIFY=1 \
    python3 "$MAC_SRC/src/scripts/installer_backend.py" install --light \
      --no-firefox --no-sddm --no-plymouth --no-nautilus --no-nautilus-bookmarks --no-oled-care \
    | tee "$DATA_DIR/macos-install.log" \
    || die "The macOS installer failed; see $DATA_DIR/macos-install.log"
  grep -q 'mac-tahoe\|mac\.tahoe' "$LOOK_CFG/plasma-org.kde.plasma.desktop-appletsrc" 2>/dev/null \
    || die "The macOS layout didn't land in this look's settings; see $DATA_DIR/macos-install.log"
  # what's installed now is newer than any menu bar or Dock built by user-plugins.sh
  rm -f "$DATA_DIR"/qt-plugins/plasma/applets/org.kde.mac.tahoe.liquid.*.so
  # round window corners on X11 too (the installer builds them for Wayland only)
  "$LOOK_DIR/user-plugins.sh" corners || warn "Couldn't build the round window corners"
  # Menu bar, app colors, wallpaper and lock screen as on a real Tahoe Mac (also runs
  # before every Tahoe session: see before-session)
  python3 "$LOOK_DIR/tahoe-finish.py" "$LOOK_CFG" || warn "Couldn't finish the Tahoe menu bar"
  # "My Apps" folder in the menu and Launchpad (also runs before every Tahoe session)
  python3 "$LOOK_DIR/my-apps-menu.py" "$LOOK_CFG" || warn "Couldn't add the My Apps folder"
  # Desktop icons line up down the right edge, as on a Mac
  look_run qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "
    desktops().forEach(function (d) {
      d.currentConfigGroup = ['General']; d.writeConfig('arrangement', 1); d.writeConfig('alignment', 1); d.reloadConfig();
    });" >/dev/null || warn "Couldn't arrange the desktop icons"
}

look_remove() {
  [[ -d $MAC_SRC ]] || { ok "macOS Tahoe isn't installed."; return 0; }
  log "Removing macOS Tahoe (asks for your password)"
  SETUP_MODE=sandbox; cmd_sandbox macos start
  look_root env MTTKDE_NO_CONFIRM=1 MAC_TAHOE_NO_UPDATE_CHECK=true \
    python3 "$MAC_SRC/src/scripts/installer_backend.py" uninstall || warn "Its uninstaller reported a problem."
  cmd_sandbox macos stop
  rm -f "$LOOK_CFG/.ready"
  ok "Removed. Its settings tree stays in $LOOK_CFG (delete it if you like)."
}

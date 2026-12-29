#!/usr/bin/env python3
"""kali-looks skins for the macOS Tahoe look: Storybook, Adventure Tale, or plain Tahoe.

Keeps everything Mac (menu bar, Dock, Launchpad, Control Center, window buttons) and
dresses it in a skin: illustrated wallpapers with night versions for dark mode, the
skin's icons for folders, files, settings and the Dock (icons.py), its title bars,
window buttons and popups (themes.py), its colors in every app, its fonts, a Terminal
profile, the lock screen and a start-up splash, a friend on the desktop, and a picture
in an empty Reminders list. Each skin is a folder next to this one with a skin.py
(storybook/skin.py, adventure/skin.py) and its art.

  storybook.py <look config tree>   before a Tahoe session starts (Plasma not running)
  storybook.py --live               once the session is up (puts the friend on the desktop)
  storybook.py use tahoe|storybook|adventure|seasons|quest    switch in the running session
  storybook.py --season             a seasonal skin's wallpaper follows the date (daily timer)
  storybook.py on | off | status    (older names: on = storybook, off = tahoe)
"""
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
MACOS = HERE.parent
sys.path.insert(0, str(HERE))
import icons as sb_icons    # noqa: E402
import themes as sb_themes  # noqa: E402
DATA = HOME / ".local/share/kali-looks"
STATE = DATA / "storybook.json"          # what it changed, to put back (name kept from the first skin)
CHOICE = DATA / "skin"                   # tahoe | storybook | adventure
OFF = DATA / "storybook-off"             # older switch: present = plain Tahoe
SHARED_ART = DATA / "storybook"          # pictures other parts read (Reminders' empty-list picture)
SCHEMES = HOME / ".local/share/color-schemes"
WALLPAPERS = HOME / ".local/share/wallpapers"
LNF = HOME / ".local/share/plasma/look-and-feel"
PLASMOIDS = HOME / ".local/share/plasma/plasmoids"
KONSOLE = HOME / ".local/share/konsole"
SWITCH = HOME / ".local/bin/mac-tahoe-theme-switch"
KVANTUM_SRC = DATA / "src/macos-tahoe/src/offline/kvantum/mac-tahoe-liquid-kde"
LAUNCHPAD = HOME / ".local/share/applications/org.kde.mac-tahoe-liquid-kde.apps.desktop"
CHANGEICONS = "/usr/lib/x86_64-linux-gnu/libexec/plasma-changeicons"
SKINS = ("storybook", "adventure", "seasons", "quest")
CHOICES = ("tahoe",) + SKINS

# what the Tahoe look uses, if nothing was saved
MAC_FONTS = {
    ("General", "font"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "menuFont"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "toolBarFont"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "taskbarFont"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "smallestReadableFont"): "SF Pro Text,8,-1,5,50,0,0,0,0,0",
    ("WM", "activeFont"): "SF Pro Display,11,-1,5,63,0,0,0,0,0",
}


# --- skins ------------------------------------------------------------------------------------
_loaded = {}


def load_skin(name):
    if name not in _loaded:
        spec = importlib.util.spec_from_file_location(f"kali_looks_skin_{name}", MACOS / name / "skin.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _loaded[name] = mod
    return _loaded[name]


S = load_skin("storybook")   # the skin the functions below work on (use())


def use(name):
    global S
    S = load_skin(name)


def chosen():
    """What the person picked: tahoe, storybook or adventure."""
    try:
        v = CHOICE.read_text().strip()
        if v in CHOICES:
            return v
    except OSError:
        pass
    return "tahoe" if OFF.exists() else "storybook"


def choose(name):
    DATA.mkdir(parents=True, exist_ok=True)
    CHOICE.write_text(name + "\n")
    if name == "tahoe":                   # look.sh and older parts read this
        OFF.write_text("")
    else:
        OFF.unlink(missing_ok=True)


# names every skin derives from its PREFIX
def kv_name(finder=False, dark=False):
    return f"mac-tahoe-liquid-kde{S.PREFIX}" + ("Finder" if finder else "") + ("Dark" if dark else "")


def scheme_name(dark):
    return f"{S.PREFIX}{'Dark' if dark else 'Light'}"


def fonts_dir():
    return HOME / f".local/share/fonts/kali-looks-{S.NAME}"


def wall_rx():
    return rf"/wallpapers/{S.PREFIX}[A-Za-z]*/?$"


def prefixes():
    return [load_skin(n).PREFIX for n in SKINS]


def any_skin_wall():
    return rf"/wallpapers/({'|'.join(prefixes())})[A-Za-z]*/?$"


def wall_url():
    return f"file://{WALLPAPERS / S.WALLPAPER}/"


def switch_swaps():
    """The Tahoe Shell's light/dark switcher names its colors and Kvantum themes itself;
    these swaps make it pick the skin's (and back for plain Tahoe)."""
    p = S.PREFIX
    return [
        ('KVANTUM_THEME_LIGHT = "mac-tahoe-liquid-kde"', f'KVANTUM_THEME_LIGHT = "mac-tahoe-liquid-kde{p}"'),
        ('KVANTUM_THEME_DARK = "mac-tahoe-liquid-kdeDark"', f'KVANTUM_THEME_DARK = "mac-tahoe-liquid-kde{p}Dark"'),
        ('"mac-tahoe-liquid-kdeFinder" + (', f'"mac-tahoe-liquid-kde{p}Finder" + ('),
        ('r"^mac-tahoe-liquid-kdeFinder(?:Dark)?=dolphin$"', f'r"^mac-tahoe-liquid-kde{p}Finder(?:Dark)?=dolphin$"'),
        ('scheme, plasma = "MacTahoeLiquidKdeDark", "MacTahoeLiquidKde-Dark"',
         f'scheme, plasma = "{p}Dark", "{p}LiquidKde-Dark"'),
        ('scheme, plasma = "MacTahoeLiquidKdeLight", "MacTahoeLiquidKde-Light"',
         f'scheme, plasma = "{p}Light", "{p}LiquidKde-Light"'),
        ('laf, icon, cursor = LAF_DARK, "MacTahoeLiquidKde-Icons-dark",',
         f'laf, icon, cursor = LAF_DARK, "{p}-Icons-dark",'),
        ('laf, icon, cursor = LAF_LIGHT, "MacTahoeLiquidKde-Icons",',
         f'laf, icon, cursor = LAF_LIGHT, "{p}-Icons",'),
        ('family = "MacGoldenGate" if window_control_style() == "glassy" else "MacTahoe"',
         f'family = "{p}"'),
        ('opposite = ("MacTahoeLiquidKdeLight" if mode == "dark"', f'opposite = ("{p}Light" if mode == "dark"'),
        ('else "MacTahoeLiquidKdeDark")', f'else "{p}Dark")'),
        ('DEFAULT_WALLPAPER = "MacTahoe"', f'DEFAULT_WALLPAPER = "{S.WALLPAPER}"'),
    ]


def log(msg):
    print(f"{S.NAME}: {msg}", flush=True)


def load_state():
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {}


def save_state(st):
    DATA.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=1))


def kread(path, group, key):
    groups = []
    for g in group.split("]["):
        groups += ["--group", g]
    r = subprocess.run(["kreadconfig6", "--file", str(path), *groups, "--key", key],
                       capture_output=True, text=True)
    return r.stdout.rstrip("\n")


def kwrite(path, group, key, value=None):
    groups = []
    for g in group.split("]["):
        groups += ["--group", g]
    tail = ["--delete"] if value is None else [value]
    # --notify: running apps, KWin's window titles and KDE's GTK settings sync hear about it
    # (without it they kept the last skin's font until the next login)
    import os
    notify = ["--notify"] if os.environ.get("DBUS_SESSION_BUS_ADDRESS") else []
    subprocess.run(["kwriteconfig6", *notify, "--file", str(path), *groups, "--key", key, *tail], check=False)


# GTK apps (and Electron ones like Claude, Discord) take the font from these, which KDE
# only rewrites when it notices the KDE font change: a skin's font could stay behind.
def gtk_font(tree, live):
    f = kread(Path(tree) / "kdeglobals", "General", "font") or "SF Pro Text,10"
    family, size = (f.split(",") + ["10"])[:2]
    try:
        size = int(float(size))
    except ValueError:
        size = 10
    changed = False
    for ini in ("gtk-3.0/settings.ini", "gtk-4.0/settings.ini"):
        g = Path(tree) / ini
        if not g.is_file():
            continue
        text = g.read_text()
        new = re.sub(r"(?m)^gtk-font-name=.*$", f"gtk-font-name={family},  {size}", text)
        if new != text:
            g.write_text(new)
            changed = True
    xs = Path(tree) / "xsettingsd/xsettingsd.conf"
    if xs.is_file():
        text = xs.read_text()
        new = re.sub(r'(?m)^Gtk/FontName ".*"$', f'Gtk/FontName "{family},  {size}"', text)
        if new != text:
            xs.write_text(new)
            changed = True
    if live:
        for key in ("font-name", "document-font-name"):
            subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", key, f"{family}  {size}"],
                           check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if changed:
            subprocess.run(["pkill", "-HUP", "-x", "xsettingsd"], check=False)
    if changed:
        log(f"GTK apps: {family}")


def copy_if_changed(src, dst):
    dst = Path(dst)
    if dst.exists() and dst.read_bytes() == Path(src).read_bytes():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    return True


def sync_tree(src, dst):
    """dst becomes a copy of src (only when something differs)."""
    src, dst = Path(src), Path(dst)
    same = dst.is_dir() and all(
        (dst / f.relative_to(src)).is_file() and (dst / f.relative_to(src)).read_bytes() == f.read_bytes()
        for f in src.rglob("*") if f.is_file())
    if not same:
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
    return not same


# --- the files everything reads -----------------------------------------------------------
REMINDERS_QML = PLASMOIDS / "org.kalilooks.widget.reminders/contents/ui/main.qml"
REMINDER_COLORS = {
    "teal": '        teal: ["#2f6b5c", "#e0b25a"],     // Adventure Tale (looks/macos/adventure)\n',
    "russet": '        russet: ["#b5562e", "#f0a860"],   // Seasons (looks/macos/seasons)\n',
    "royal": '        royal: ["#3348c8", "#f4c430"],    // Pixel Quest (looks/macos/quest)\n',
}


def install_files():
    changed = []
    art = S.DIR / "art"
    for f in [*(S.DIR / "fonts").glob("*.ttf"), *(S.DIR / "fonts").glob("*.txt")]:
        if copy_if_changed(f, fonts_dir() / f.name) and f.suffix == ".ttf":
            changed.append("fonts")
    if "fonts" in changed:
        subprocess.run(["fc-cache", "-f", str(fonts_dir())], check=False)
    for f in S.DIR.glob("*.colors"):
        copy_if_changed(f, SCHEMES / f.name)
    # wallpaper packages: the day picture, and the night one in dark mode
    for pack, (day, night, title) in S.WALLPAPER_PACKS.items():
        if not (art / day).is_file():
            continue
        wp = WALLPAPERS / pack
        meta = json.dumps({"KPlugin": {"Id": pack, "Name": title, "License": "CC-BY-SA-4.0",
                                       "Authors": [{"Name": "kali-looks (art made with ChatGPT)"}]}}, indent=1)
        if not (wp / "metadata.json").is_file() or (wp / "metadata.json").read_text() != meta:
            wp.mkdir(parents=True, exist_ok=True)
            (wp / "metadata.json").write_text(meta)
        copy_if_changed(art / day, wp / "contents/images/1920x1080.jpg")
        copy_if_changed(art / (night if (art / night).is_file() else day), wp / "contents/images_dark/1920x1080.jpg")
        copy_if_changed(art / day, wp / "contents/screenshot.jpg")
    # start-up splash (a look-and-feel package holding only a splash)
    tmp = DATA / f"{S.NAME}-splash-build"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(S.DIR / "splash", tmp)
    (tmp / "contents/splash/images").mkdir(parents=True, exist_ok=True)
    for name in S.SPLASH_PICS:
        if (art / name).is_file():
            shutil.copyfile(art / name, tmp / "contents/splash/images" / name)
    if sync_tree(tmp, LNF / S.SPLASH_ID):
        changed.append("splash")
    shutil.rmtree(tmp, ignore_errors=True)
    # the friend on the desktop
    tmp = DATA / f"{S.NAME}-friend-build"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(S.DIR / S.FRIEND_DIR, tmp)
    (tmp / "contents/images").mkdir(parents=True, exist_ok=True)
    pics = [f for g in S.FRIEND_PICS for f in art.glob(g)]
    for f in pics:
        shutil.copyfile(f, tmp / "contents/images" / f.name)
    if sync_tree(tmp, PLASMOIDS / S.FRIEND_ID):
        changed.append("desktop friend")
    shutil.rmtree(tmp, ignore_errors=True)
    # the picture the Reminders widget shows in an empty list (it looks for this one name)
    if (art / S.EMPTY_LIST_PIC).is_file():
        copy_if_changed(art / S.EMPTY_LIST_PIC, SHARED_ART / "mochi-sleep.png")
    # ... and the list color this skin tints it with
    if REMINDERS_QML.is_file() and S.REMINDERS_COLOR in REMINDER_COLORS:
        q = REMINDERS_QML.read_text()
        if f"{S.REMINDERS_COLOR}: [" not in q and "        plum: [" in q:
            REMINDERS_QML.write_text(q.replace("        plum: [", REMINDER_COLORS[S.REMINDERS_COLOR] + "        plum: [", 1))
    # Terminal
    for f in (S.DIR / "konsole").iterdir():
        copy_if_changed(f, KONSOLE / f.name)
    if sb_icons.build(S):
        changed.append("icons")
    changed += sb_themes.build(S)
    if changed:
        log("installed " + ", ".join(dict.fromkeys(changed)))


def remove_files():
    shutil.rmtree(SHARED_ART, ignore_errors=True)   # Reminders goes back to "No Reminders"


# --- Kvantum: the skin's copies of Tahoe's Qt theme ----------------------------------------
def recolor_kvconfig(text, colors):
    out, in_colors = [], False
    for line in text.splitlines():
        if line.startswith("["):
            in_colors = line.strip() == "[GeneralColors]"
        elif in_colors and "=" in line:
            k = line.split("=", 1)[0].strip()
            if k in colors:
                line = f"{k}={colors[k]}"
        out.append(line)
    return "\n".join(out) + "\n"


def recolor_svg(text, swaps, tints=()):
    for old, new in swaps.items():
        text = re.sub(re.escape(old), new, text, flags=re.I)
    for old, new in tints:
        text = text.replace(old, new)
    return text


def kvantum(tree):
    kv = Path(tree) / "Kvantum"
    made = 0
    # (skin name, source dir, source name, colors, svg swaps)
    for name, src_dir, src_name, colors, swaps in (
        (kv_name(), KVANTUM_SRC, "mac-tahoe-liquid-kde", S.KV_LIGHT, S.SVG_LIGHT),
        (kv_name(dark=True), KVANTUM_SRC, "mac-tahoe-liquid-kdeDark", S.KV_DARK, S.SVG_DARK),
        (kv_name(finder=True), kv / "mac-tahoe-liquid-kdeFinder", "mac-tahoe-liquid-kdeFinder", S.KV_LIGHT, S.SVG_LIGHT),
        (kv_name(True, True), kv / "mac-tahoe-liquid-kdeFinderDark", "mac-tahoe-liquid-kdeFinderDark", S.KV_DARK, S.SVG_DARK),
    ):
        cfg, svg = src_dir / (src_name + ".kvconfig"), src_dir / (src_name + ".svg")
        if not (cfg.is_file() and svg.is_file()):
            continue
        dst = kv / name
        dst.mkdir(parents=True, exist_ok=True)
        mode = "dark" if name.endswith("Dark") else "light"
        new_cfg = recolor_kvconfig(cfg.read_text(), colors)
        for a, b in S.TEXT_SWAPS[mode].items():
            new_cfg = re.sub(re.escape(a), b, new_cfg, flags=re.I)
        new_cfg = new_cfg.replace("text.shadow=true", "text.shadow=false")
        new_svg = recolor_svg(svg.read_text(), swaps, S.SVG_TINTS[mode])
        for path, text in ((dst / (name + ".kvconfig"), new_cfg), (dst / (name + ".svg"), new_svg)):
            if not path.exists() or path.read_text() != text:
                path.write_text(text)
                made += 1
    if made:
        log("Kvantum: themes built")


def kvantum_choose(tree, on, dark):
    chooser = Path(tree) / "Kvantum/kvantum.kvconfig"
    if not chooser.exists():
        return
    base = kv_name() if on else "mac-tahoe-liquid-kde"
    finder = kv_name(finder=True) if on else "mac-tahoe-liquid-kdeFinder"
    theme = base + ("Dark" if dark else "")
    text = chooser.read_text()
    text = re.sub(r"(?m)^theme=.*$", f"theme={theme}", text) if re.search(r"(?m)^theme=", text) \
        else text.replace("[General]", f"[General]\ntheme={theme}", 1)
    text = re.sub(rf"(?m)^mac-tahoe-liquid-kde({'|'.join(prefixes())})?Finder(Dark)?=dolphin$",
                  f"{finder}{'Dark' if dark else ''}=dolphin", text)
    if chooser.read_text() != text:
        chooser.write_text(text)
        log(f"Kvantum: apps drawn with {theme}")


# --- kdeglobals: colors and fonts ----------------------------------------------------------
def is_dark(tree):
    return kread(Path(tree) / "kdeglobals", "General", "ColorScheme").endswith("Dark")


def apply_scheme_offline(tree, name):
    """Copies a color scheme into kdeglobals the way Plasma's Colors page does (for a
    session that hasn't started yet; a running one uses plasma-apply-colorscheme)."""
    src = SCHEMES / f"{name}.colors"
    kg = Path(tree) / "kdeglobals"
    if not src.exists() or kread(kg, "General", "ColorScheme") == name:
        return
    group = None
    for line in src.read_text().splitlines():
        if line.startswith("["):
            group = line.strip()[1:-1]
            continue
        if not line.strip() or "=" not in line or group is None:
            continue
        if group.startswith("Colors:") or group in ("WM", "ColorEffects:Disabled", "ColorEffects:Inactive"):
            k, v = line.split("=", 1)
            kwrite(kg, group, k, v)
    kwrite(kg, "General", "ColorScheme", name)
    kwrite(kg, "General", "ColorSchemeHash", hashlib.sha1(src.read_bytes()).hexdigest())
    log(f"colors: {name}")


def fonts(tree, on, st):
    kg = Path(tree) / "kdeglobals"
    saved = st.setdefault("fonts", {})
    for (group, key), value in S.FONT_KEYS.items():
        cur = kread(kg, group, key)
        if on:
            if cur != value:
                saved.setdefault(f"{group}/{key}", cur)
                kwrite(kg, group, key, value)
        else:
            old = saved.get(f"{group}/{key}") or MAC_FONTS[(group, key)]
            if cur == value:
                kwrite(kg, group, key, old)
    if not on:
        st.pop("fonts", None)


# --- the Tahoe Shell's light/dark switcher ---------------------------------------------------
def patch_switch(on):
    """Back to Tahoe's own names for every skin first, then (on) the current skin's."""
    if not SWITCH.is_file():
        return False
    text = SWITCH.read_text()
    # an older Storybook changed only part of some lines; and the wallpaper it names may differ
    new = text.replace('scheme, plasma = "StorybookDark", "MacTahoeLiquidKde-Dark"',
                       'scheme, plasma = "MacTahoeLiquidKdeDark", "MacTahoeLiquidKde-Dark"')
    new = new.replace('scheme, plasma = "StorybookLight", "MacTahoeLiquidKde-Light"',
                      'scheme, plasma = "MacTahoeLiquidKdeLight", "MacTahoeLiquidKde-Light"')
    new = re.sub(rf'DEFAULT_WALLPAPER = "({"|".join(prefixes())})[A-Za-z]*"', 'DEFAULT_WALLPAPER = "MacTahoe"', new)
    keep = S
    for name in SKINS:
        use(name)
        for mac, skin in switch_swaps():
            if not skin.startswith("DEFAULT_WALLPAPER"):
                new = new.replace(skin, mac)
    use(keep.NAME)
    if on:
        for mac, skin in switch_swaps():
            new = new.replace(mac, skin)
    if new != text:
        SWITCH.write_text(new)
        log("light/dark switch " + (f"follows the {S.TITLE} colors" if on else "back to Mac colors"))
        return True
    return False


# --- wallpaper, lock screen, splash, Terminal -------------------------------------------------
def is_ours(url):
    return bool(re.search(any_skin_wall(), url or ""))


def _wallpaper_lines(rc):
    group = ""
    lines = rc.read_text().splitlines()
    for i, line in enumerate(lines):
        if line.startswith("["):
            group = line
        elif line.startswith("Image=") and group.endswith("[Wallpaper][org.kde.image][General]"):
            yield lines, i


def wallpaper_images(rc):
    return [lines[i].split("=", 1)[1] for lines, i in _wallpaper_lines(rc)]


def set_wallpaper_images(rc, url, only=None):
    lines = rc.read_text().splitlines()
    for _, i in list(_wallpaper_lines(rc)):
        if only is None or re.search(only, lines[i]):
            lines[i] = f"Image={url}"
    rc.write_text("\n".join(lines) + "\n")


def wallpaper_files(tree, on, st):
    """Before Plasma starts: every desktop and the lock screen get the skin's picture
    the first time (one you pick yourself afterwards stays), and get back what they
    had for plain Tahoe."""
    tree = Path(tree)
    rc = tree / "plasma-org.kde.plasma.desktop-appletsrc"
    lock = tree / "kscreenlockerrc"
    if on and not st.get("wallpaper_done"):
        if rc.exists():
            olds = [u for u in wallpaper_images(rc) if not is_ours(u)]
            if olds:
                st["wallpaper"] = olds[0]
            set_wallpaper_images(rc, wall_url())
        old_lock = kread(lock, "Greeter][Wallpaper][org.kde.image][General", "Image")
        st["lock"] = "" if is_ours(old_lock) else old_lock
        kwrite(lock, "Greeter", "WallpaperPlugin", "org.kde.image")
        kwrite(lock, "Greeter][Wallpaper][org.kde.image][General", "Image", wall_url())
        st["wallpaper_done"] = True
        log(f"wallpaper and lock screen: {S.TITLE}")
    elif not on and st.get("wallpaper_done"):
        old = st.get("wallpaper") or "file://" + str(WALLPAPERS / "MacTahoe") + "/"
        if rc.exists():
            set_wallpaper_images(rc, old, only=any_skin_wall())
        if is_ours(kread(lock, "Greeter][Wallpaper][org.kde.image][General", "Image")):
            kwrite(lock, "Greeter][Wallpaper][org.kde.image][General", "Image",
                   st.get("lock") or str(WALLPAPERS / "MacTahoe") + "/")
        for k in ("wallpaper_done", "wallpaper", "lock"):
            st.pop(k, None)


def look_themes(tree, on, dark):
    """Icons, title bars and Plasma style (the Tahoe switcher writes the same keys)."""
    v = "Dark" if dark else "Light"
    tree = Path(tree)
    p = S.PREFIX if on else "MacTahoeLiquidKde"
    icon = (f"{S.PREFIX}-Icons" if on else "MacTahoeLiquidKde-Icons") + ("-dark" if dark else "")
    deco = plasma = f"{p}LiquidKde-{v}" if on else f"MacTahoeLiquidKde-{v}"
    kwrite(tree / "kdeglobals", "Icons", "Theme", icon)
    kwrite(tree / "kwinrc", "org.kde.kdecoration2", "library", "org.kde.kwin.aurorae")
    kwrite(tree / "kwinrc", "org.kde.kdecoration2", "theme", f"__aurorae__svg__{deco}")
    kwrite(tree / "plasmarc", "Theme", "name", plasma)
    return icon, plasma


# An older Storybook drew its pictures into the Dock's own role icons; this only puts
# Tahoe's back if any are still there.
DOCK_ICONS = PLASMOIDS / "org.kde.mac.tahoe.liquid.taskmanager/contents/icons"
DOCK_BACKUP = DATA / "storybook-dock-icons"
DOCK_ROLES = ("files", "settings", "notes", "photos", "music", "calendar", "mail", "store", "video")
OURS = "<!-- kali-looks storybook -->"


def dock_icons_restore():
    changed = 0
    for variant in ("light", "dark"):
        for role in DOCK_ROLES:
            f = DOCK_ICONS / variant / f"{role}.svg"
            back = DOCK_BACKUP / variant / f"{role}.svg"
            if f.is_file() and OURS in f.read_text(errors="replace") and back.is_file():
                f.write_text(back.read_text())
                changed += 1
    if changed:
        log(f"Dock pictures: Mac ({changed})")


# Tahoe's menu bar, status menus, Control Center and notifications (the controlcenter
# widget), Launchpad and kali-looks' menu bar extras name SF Pro and Mac blue in their
# QML. A skin swaps in its fonts and accent, and its Control Center tile color.
# Originals are kept to put back.
QML_PLASMOIDS = ("org.kde.mac-tahoe-liquid-kde.controlcenter", "org.kde.mac-tahoe-liquid-kde.launcher",
                 "org.kde.mac.tahoe.liquid.taskmanager",
                 "org.kalilooks.tahoe.claudeusage", "org.kalilooks.tahoe.focustimer",
                 "org.kalilooks.tahoe.inputmenu", "org.kalilooks.tahoe.sysload")
QML_BACKUP = DATA / "storybook-qml"


def qml_swaps(skin=None):
    s = skin or S
    n = s.NAME
    return [
        ('"SF Pro Text"', f'"{s.BODY_FONT}"'), ('"SF Pro Display"', f'"{s.TITLE_FONT}"'),
        *s.QML_ACCENTS,
        # the Dock's Finder, Settings, Notes, Photos... pictures are built into its binary;
        # ask the icon theme for the skin's instead (icons.py names them)
        ("|| backend.dockRoleIcon(dockRole, darkDockIcons))",
         '|| (["files", "settings", "notes", "photos", "music", "calendar", "mail", "store", "video"]'
         f'.indexOf(dockRole) >= 0 ? "{n}-dock-" + dockRole : backend.dockRoleIcon(dockRole, darkDockIcons)))'),
        # Launchpad's Dock button
        ("readonly property var dockButtonIcon: Plasmoid.icon", f'readonly property var dockButtonIcon: "{n}-launchpad"'),
        ("color: tile.lightMode ? Qt.rgba(1, 1, 1, glassSettings.lightOpacity >= 0 ? glassSettings.lightOpacity : tile.lightFallback)",
         f"color: tile.lightMode ? Qt.rgba({s.TILE_LIGHT_RGB}, Math.max(0.7, glassSettings.lightOpacity >= 0 ? glassSettings.lightOpacity : tile.lightFallback))"),
    ]


def _swapped(text, swaps):
    for a, b in swaps:
        text = text.replace(a, b)
    return text


def _unskinned(text):
    """text with every skin's swaps taken back out (for a file something else changed
    after a skin dressed it, so the saved copy is out of date)."""
    for name in SKINS:
        for a, b in reversed(qml_swaps(load_skin(name))):
            if a != b:
                text = text.replace(b, a)
    return text


def _sha(text):
    return hashlib.sha1(text.encode()).hexdigest()


def qml_touch(on, st):
    done = st.setdefault("qml", {})
    swaps = qml_swaps()
    n = 0
    for pid in QML_PLASMOIDS:
        root = PLASMOIDS / pid
        for f in [*root.rglob("*.qml"), *root.rglob("*.js")] if root.is_dir() else []:
            key = str(f.relative_to(PLASMOIDS))
            text = f.read_text(errors="replace")
            back = QML_BACKUP / key
            # the plain version: the saved copy while the file is exactly what a skin
            # made, otherwise the file with any skin's swaps taken out
            if key in done and _sha(text) == done[key] and back.is_file():
                plain = back.read_text(errors="replace")
            else:
                plain = _unskinned(text)
            if on:
                new = _swapped(plain, swaps)
                if new == plain:
                    if plain != text:
                        f.write_text(plain)
                        n += 1
                    done.pop(key, None)
                    continue
                if new != text:
                    f.write_text(new)
                    n += 1
                back.parent.mkdir(parents=True, exist_ok=True)
                if not back.is_file() or back.read_text(errors="replace") != plain:
                    back.write_text(plain)
                done[key] = _sha(new)
            else:
                if plain != text:
                    f.write_text(plain)
                    n += 1
                done.pop(key, None)
    if not on:
        st.pop("qml", None)
    if n:
        log(f"menu bar and Control Center: {S.TITLE if on else 'Mac'} ({n} files)")


# The Tahoe Dock (compiled; its QML is inside its plugin) draws Finder, Settings, Photos...
# with built-in Mac pictures while "macOSDockIcons" is on. Off, it uses the icon theme:
# the skin's icons.
def dock_mac_icons_file(tree, on, st):
    rc = Path(tree) / "plasma-org.kde.plasma.desktop-appletsrc"
    if not rc.exists():
        return
    text = rc.read_text()
    if on and "macOSDockIcons=true" in text:
        rc.write_text(text.replace("macOSDockIcons=true", "macOSDockIcons=false"))
        st["dock_mac_icons"] = True
    elif not on and st.pop("dock_mac_icons", False):
        rc.write_text(text.replace("macOSDockIcons=false", "macOSDockIcons=true"))


DOCK_JS = """panels().forEach(function (p) { p.widgets().forEach(function (w) {
    if (w.type !== "org.kde.mac.tahoe.liquid.icontasks" && w.type !== "org.kde.mac.tahoe.liquid.taskmanager") return;
    w.currentConfigGroup = ["General"];
    if (String(w.readConfig("macOSDockIcons", false)) === "FROM") { w.writeConfig("macOSDockIcons", TO); print("changed"); }
}); });"""


def dock_mac_icons_live(on, st):
    if on:
        if "changed" in plasma_js(DOCK_JS.replace("FROM", "true").replace("TO", "false")):
            st["dock_mac_icons"] = True
    elif st.pop("dock_mac_icons", False):
        plasma_js(DOCK_JS.replace("FROM", "false").replace("TO", "true"))


def launchpad(on, st):
    """The Dock's Launchpad gets the skin's grid tile (the file is this look's own)."""
    f = LAUNCHPAD
    if not f.exists():
        return
    text = f.read_text()
    m = re.search(r"(?m)^Icon=(.*)$", text)
    cur = m.group(1) if m else ""
    mine = f"{S.NAME}-launchpad"
    skin_icons = [f"{n}-launchpad" for n in SKINS]
    if on and cur != mine:
        if cur not in skin_icons:
            st["launchpad_icon"] = cur
        f.write_text(re.sub(r"(?m)^Icon=.*$", f"Icon={mine}", text))
    elif not on and cur in skin_icons:
        f.write_text(re.sub(r"(?m)^Icon=.*$", "Icon=" + (st.pop("launchpad_icon", "") or "view-app-grid"), text))


def splash(tree, on):
    rc = Path(tree) / "ksplashrc"
    if on:
        kwrite(rc, "KSplash", "Engine", "KSplashQML")
        kwrite(rc, "KSplash", "Theme", S.SPLASH_ID)
    elif kread(rc, "KSplash", "Theme") in [load_skin(n).SPLASH_ID for n in SKINS]:
        kwrite(rc, "KSplash", "Theme")


def terminal(tree, on):
    rc = Path(tree) / "konsolerc"
    if on:
        kwrite(rc, "Desktop Entry", "DefaultProfile", f"{S.PREFIX}.profile")
    elif kread(rc, "Desktop Entry", "DefaultProfile") in [f"{load_skin(n).PREFIX}.profile" for n in SKINS]:
        kwrite(rc, "Desktop Entry", "DefaultProfile")


# --- running session ---------------------------------------------------------------------------
def qdbus():
    return shutil.which("qdbus6") or shutil.which("qdbus")


def plasma_js(js):
    q = qdbus()
    if not q:
        return ""
    r = subprocess.run([q, "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", js],
                       capture_output=True, text=True)
    return r.stdout.strip()


PLACE_FRIEND = """(function () {
    if (knownWidgetTypes.indexOf("FRIEND") < 0) { print("not ready"); return; }
    const desk = Array.from(desktops()).find(d => d.screen === 0);
    if (!desk) { print("not ready"); return; }
    if (desk.widgets().some(w => w.type === "FRIEND")) { print("there"); return; }
    const g = screenGeometry(0);
    // bottom left, clear of the Dock in the middle
    desk.addWidget("FRIEND", 56, g.height - 300, 170, 200);
    print("placed");
})();"""

REMOVE_FRIENDS = """desktops().forEach(function (d) {
    d.widgets().forEach(function (w) { if (IDS.indexOf(w.type) >= 0) w.remove(); });
});"""

TINT_JS = """desktops().forEach(function (d) {
    d.widgets().forEach(function (w) {
        if (w.type !== "org.kalilooks.widget.reminders") return;
        w.currentConfigGroup = ["General"];
        if (w.readConfig("listColor", "blue") === "FROM") w.writeConfig("listColor", "TO");
    });
});"""


def tint_reminders(on):
    a, b = ("blue", S.REMINDERS_COLOR) if on else (S.REMINDERS_COLOR, "blue")
    plasma_js(TINT_JS.replace("FROM", a).replace("TO", b))


WALL_JS = """desktops().forEach(function (d) {
    if (d.screen < 0) return;
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "URL");
});"""


def friend_mark():
    # Storybook's marker kept its first name
    return ".kali-looks-pip-placed" if S.NAME == "storybook" else f".kali-looks-{S.NAME}-friend-placed"


def place_friend():
    tree = (HOME / ".config").resolve()
    mark = tree / friend_mark()
    if mark.exists() or not (PLASMOIDS / S.FRIEND_ID).is_dir():
        return
    import time
    for _ in range(40):
        out = plasma_js(PLACE_FRIEND.replace("FRIEND", S.FRIEND_ID))
        if out in ("placed", "there"):
            mark.write_text("")
            log("the desktop friend is on the desktop")
            return
        time.sleep(1.5)


def remove_friends():
    ids = json.dumps([load_skin(n).FRIEND_ID for n in SKINS])
    plasma_js(REMOVE_FRIENDS.replace("IDS", ids))


# --- a seasonal skin: its wallpaper follows the date ----------------------------------------
SEASON_UNIT = "kali-looks-skin-season"


def season_timer(tree):
    """A daily timer (and one shortly after login) that runs `storybook.py --season`; it
    does nothing unless a skin with SEASONAL wallpapers is on. In this look's own config,
    so it only runs in the Tahoe session. True when it wrote anything."""
    unit_dir = Path(tree) / "systemd/user"
    units = {
        f"{SEASON_UNIT}.service": f"""[Unit]
Description=kali-looks: a seasonal skin's wallpaper follows the date

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 {HERE / 'storybook.py'} --season
""",
        f"{SEASON_UNIT}.timer": """[Unit]
Description=kali-looks: check the season once a day

[Timer]
OnStartupSec=90
OnCalendar=*-*-* 00:05
Persistent=true

[Install]
WantedBy=timers.target
""",
    }
    changed = False
    for name, text in units.items():
        f = unit_dir / name
        if not f.is_file() or f.read_text() != text:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
            changed = True
    link = unit_dir / "timers.target.wants" / f"{SEASON_UNIT}.timer"
    if not link.is_symlink():
        link.parent.mkdir(parents=True, exist_ok=True)
        link.unlink(missing_ok=True)
        link.symlink_to(unit_dir / f"{SEASON_UNIT}.timer")
        changed = True
    return changed


def season_now():
    """When the date says another season than the wallpaper: that season's wallpaper on
    every screen and the lock screen. Only while the wallpaper is one of the skin's
    seasonal ones, so a picture you chose yourself stays."""
    want = chosen()
    if want == "tahoe":
        return
    use(want)
    seasonal = getattr(S, "SEASONAL", None)
    if not seasonal:
        return
    target = S.wallpaper_now()
    tree = live_tree()
    rc = tree / "plasma-org.kde.plasma.desktop-appletsrc"
    cur = wallpaper_images(rc) if rc.exists() else []
    # (desktops of screens not plugged in now keep whatever they had: only skin pictures count)
    names = {re.sub(r"^file://", "", u).rstrip("/").rsplit("/", 1)[-1] for u in cur
             if re.search(any_skin_wall(), u)}
    if not names or not names <= set(seasonal) or names == {target}:
        return
    url = f"file://{WALLPAPERS / target}/"
    plasma_js(WALL_JS.replace("URL", url))
    set_wallpaper_images(rc, url, only=rf"/wallpapers/({'|'.join(seasonal)})/?$")
    lock = tree / "kscreenlockerrc"
    if re.search(any_skin_wall(), kread(lock, "Greeter][Wallpaper][org.kde.image][General", "Image")):
        kwrite(lock, "Greeter][Wallpaper][org.kde.image][General", "Image", url)
    patch_switch(True)                      # the light/dark switch names the new one
    log(f"wallpaper: {target} (the season changed)")


def live_tree():
    """The running session's config tree (this look's)."""
    import os
    return Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config").resolve()


def apply_live(on, quick=False):
    """Puts the current skin on (or takes it off) in the running session. quick: another
    skin goes on right after, so the colors and themes it would apply are left to that."""
    tree = live_tree()
    st = load_state()
    dark = is_dark(tree)
    # remember the wallpapers first: the Tahoe switcher below may already put the skin's up
    if on and not st.get("wallpaper_done"):
        rc = tree / "plasma-org.kde.plasma.desktop-appletsrc"
        olds = [u for u in (wallpaper_images(rc) if rc.exists() else []) if not is_ours(u)]
        st["wallpaper"] = olds[0] if olds else ""
        lock = kread(tree / "kscreenlockerrc", "Greeter][Wallpaper][org.kde.image][General", "Image")
        st["lock"] = "" if is_ours(lock) else lock
        st["wallpaper_done"] = True
        save_state(st)
    if on:
        install_files()
        kvantum(tree)
        if season_timer(tree):
            subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
            subprocess.run(["systemctl", "--user", "start", f"{SEASON_UNIT}.timer"], check=False)
    patch_switch(on)
    fonts(tree, on, st)
    gtk_font(tree, live=True)
    splash(tree, on)
    terminal(tree, on)
    icon, plasma = look_themes(tree, on, dark)
    launchpad(on, st)
    dock_icons_restore()
    qml_touch(on, st)
    if not quick:
        # colors and Kvantum, live, through the Tahoe switcher (it now names the right ones)
        mode = "dark" if dark else "light"
        if SWITCH.is_file():
            subprocess.run([sys.executable, str(SWITCH), mode], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        else:
            name = scheme_name(dark) if on else ("MacTahoeLiquidKdeDark" if dark else "MacTahoeLiquidKdeLight")
            subprocess.run(["plasma-apply-colorscheme", name], check=False)
        kvantum_choose(tree, on, dark)
        if Path(CHANGEICONS).exists():
            subprocess.run([CHANGEICONS, icon], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["plasma-apply-desktoptheme", plasma], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # fonts reach running apps
        subprocess.run(["dbus-send", "--session", "--type=signal", "/KGlobalSettings",
                        "org.kde.KGlobalSettings.notifyChange", "int32:1", "int32:0"], check=False)
    if on:
        # wallpaper on every screen, and the lock screen
        plasma_js(WALL_JS.replace("URL", wall_url()))
        kwrite(tree / "kscreenlockerrc", "Greeter][Wallpaper][org.kde.image][General", "Image", wall_url())
        remove_friends()
        (tree / friend_mark()).unlink(missing_ok=True)
        place_friend()
        tint_reminders(True)
        st["reminders_tinted"] = True
        dock_mac_icons_live(True, st)
        st["skin"] = S.NAME
    else:
        if st.get("wallpaper_done") and not quick:
            old = st.get("wallpaper") or "file://" + str(WALLPAPERS / "MacTahoe") + "/"
            plasma_js(WALL_JS.replace("URL", old))
            kwrite(tree / "kscreenlockerrc", "Greeter][Wallpaper][org.kde.image][General", "Image",
                   st.get("lock") or str(WALLPAPERS / "MacTahoe") + "/")
        if not quick:
            for k in ("wallpaper_done", "wallpaper", "lock"):
                st.pop(k, None)
        remove_friends()
        if st.pop("reminders_tinted", None):
            tint_reminders(False)
        dock_mac_icons_live(False, st) if not quick else None
        remove_files()
        st.pop("skin", None)
    if not quick:
        # window titles in the new font now, not at the next login
        q = qdbus()
        if q:
            subprocess.run([q, "org.kde.KWin", "/KWin", "reconfigure"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    save_state(st)


def applied(st):
    """The skin the session's files carry now (None: plain Tahoe)."""
    if st.get("skin") in SKINS:
        return st["skin"]
    if st.get("qml") or st.get("wallpaper_done") or st.get("fonts"):
        return "storybook"                       # from before there was more than one skin
    return None


def switch_live(want):
    st = load_state()
    had = applied(st)
    if had and had != want:
        use(had)
        apply_live(False, quick=want != "tahoe")
    if want != "tahoe":
        use(want)
        apply_live(True)
    elif not had:
        apply_live(False)                        # tidy up anything left over
    choose(want)
    # The menu bar, Control Center and Dock keep the skin they started with (their QML,
    # fonts and the Dock's own icon names) until Plasma's shell starts again, and KWin keeps
    # the window-title font it started with: restart both now (a few seconds; open windows
    # and apps aren't touched). KWin only on X11, where it can be replaced under the windows.
    import os
    import time
    if shutil.which("systemctl"):
        units = ["plasma-plasmashell.service"]
        if os.environ.get("XDG_SESSION_TYPE") == "x11":
            units.insert(0, "plasma-kwin_x11.service")
        for unit in units:
            subprocess.run(["systemctl", "--user", "restart", unit], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
            time.sleep(2)


def offline(tree, on, st):
    if on:
        install_files()
        kvantum(tree)
        season_timer(tree)
    patch_switch(on)
    dark = is_dark(tree)
    if on:
        apply_scheme_offline(tree, scheme_name(dark))
    elif kread(Path(tree) / "kdeglobals", "General", "ColorScheme").startswith(tuple(prefixes())):
        apply_scheme_offline(tree, "MacTahoeLiquidKdeDark" if dark else "MacTahoeLiquidKdeLight")
    kvantum_choose(tree, on, dark)
    look_themes(tree, on, dark)
    launchpad(on, st)
    dock_icons_restore()
    qml_touch(on, st)
    dock_mac_icons_file(tree, on, st)
    fonts(tree, on, st)
    gtk_font(tree, live=False)
    wallpaper_files(tree, on, st)
    splash(tree, on)
    terminal(tree, on)
    if on:
        st["skin"] = S.NAME
    else:
        remove_files()
        st.pop("skin", None)


def before_session(tree):
    st = load_state()
    want = chosen()
    had = applied(st)
    if had and had != want:
        use(had)
        offline(tree, False, st)
        if want != "tahoe":
            # the next skin's wallpaper goes up too (the old one was the last skin's)
            st.pop("wallpaper_done", None)
    if want != "tahoe":
        use(want)
        offline(tree, True, st)
    else:
        use(had or "storybook")
        offline(tree, False, st)
    save_state(st)


def main():
    args = sys.argv[1:]
    if args == ["--live"]:
        want = chosen()
        if want != "tahoe":
            use(want)
            place_friend()
            st = load_state()
            if not st.get("reminders_tinted"):     # once; a color you pick yourself stays
                tint_reminders(True)
                st["reminders_tinted"] = True
                save_state(st)
            season_now()
        return
    if args == ["--season"]:
        season_now()
        return
    if args == ["status"]:
        print(chosen())
        return
    if args in (["on"], ["off"]):
        args = ["use", "storybook" if args[0] == "on" else "tahoe"]
    if len(args) == 2 and args[0] == "use" and args[1] in CHOICES:
        switch_live(args[1])
        title = "macOS Tahoe" if args[1] == "tahoe" else load_skin(args[1]).TITLE
        print(f"{title} is on.")
        return
    if len(args) != 1:
        sys.exit(__doc__)
    before_session(args[0])


if __name__ == "__main__":
    main()

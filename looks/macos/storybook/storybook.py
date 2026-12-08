#!/usr/bin/env python3
"""kali-looks: the Storybook touch for the macOS Tahoe look.

Keeps everything Mac (menu bar, Dock, Launchpad, Control Center, window buttons) and
dresses it in the storybook style: illustrated wallpapers with night versions for dark
mode (a picnic meadow, Pip's lake, the cats' reading nook), storybook icons for folders,
files, settings and the Dock (icons.py), cream title bars with pastel window buttons and
cream popups (themes.py), cream-and-plum colors in every app with lavender selections,
Fredoka window titles over Nunito text, a storybook Terminal, the lock screen and a
start-up splash, Mochi the kitten (or Pip) on the desktop, and Mochi napping in an empty
Reminders list.
Art: pastel illustrations made with ChatGPT (see README.md).

  storybook.py <look config tree>   before a Tahoe session starts (Plasma not running)
  storybook.py --live               once the session is up (puts Pip on the desktop)
  storybook.py on | off | status    switch it in the running session
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import icons as sb_icons    # noqa: E402
import themes as sb_themes  # noqa: E402
ART = HERE / "art"
DATA = HOME / ".local/share/kali-looks"
STATE = DATA / "storybook.json"          # what it changed, to put back on "off"
OFF = DATA / "storybook-off"             # present = switched off
SHARED_ART = DATA / "storybook"          # pictures other parts read (Reminders' empty Pip)
FONTS = HOME / ".local/share/fonts/kali-looks-storybook"
SCHEMES = HOME / ".local/share/color-schemes"
WALLPAPERS = HOME / ".local/share/wallpapers"
LNF = HOME / ".local/share/plasma/look-and-feel"
PLASMOIDS = HOME / ".local/share/plasma/plasmoids"
KONSOLE = HOME / ".local/share/konsole"
SWITCH = HOME / ".local/bin/mac-tahoe-theme-switch"
KVANTUM_SRC = DATA / "src/macos-tahoe/src/offline/kvantum/mac-tahoe-liquid-kde"
WALLPAPER = "StorybookMeadow"           # the one it puts up; the others are in the wallpaper picker
# package -> (day picture, night picture for dark mode, name)
WALLPAPER_PACKS = {
    "StorybookMeadow": ("meadow_day.jpg", "meadow_night.jpg", "Storybook: Picnic Meadow"),
    "Storybook": ("day.jpg", "night.jpg", "Storybook: Pip's Lake"),
    "StorybookNook": ("nook_day.jpg", "nook_night.jpg", "Storybook: Cats' Reading Nook"),
    "StorybookSeaside": ("seaside_day.jpg", "seaside_night.jpg", "Storybook: Seaside Village"),
    "StorybookMushroom": ("mushroom_day.jpg", "mushroom_night.jpg", "Storybook: Mushroom Glade"),
    "StorybookBalloons": ("balloons_day.jpg", "balloons_night.jpg", "Storybook: Lavender Balloons"),
    "StorybookWinter": ("winter_day.jpg", "winter_night.jpg", "Storybook: Snowy Pond"),
    "StorybookIslands": ("islands_day.jpg", "islands_night.jpg", "Storybook: Sky Islands"),
    "StorybookGarden": ("garden_day.jpg", "garden_night.jpg", "Storybook: Blossom Garden"),
}
WALL_RX = r"/wallpapers/Storybook[A-Za-z]*/?$"
LAUNCHPAD = HOME / ".local/share/applications/org.kde.mac-tahoe-liquid-kde.apps.desktop"
CHANGEICONS = "/usr/lib/x86_64-linux-gnu/libexec/plasma-changeicons"
SPLASH = "org.kalilooks.storybook.splash"
PIP = "org.kalilooks.storybook.pip"
PIP_PLACED = ".kali-looks-pip-placed"

# Text: Nunito (SemiBold-ish 600 is Qt5 weight 63; Medium 500 is 57). Titles: Fredoka.
FONT_KEYS = {
    ("General", "font"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "menuFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "toolBarFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "taskbarFont"): "Nunito,10,-1,5,57,0,0,0,0,0",
    ("General", "smallestReadableFont"): "Nunito,8,-1,5,57,0,0,0,0,0",
    ("WM", "activeFont"): "Fredoka,11,-1,5,63,0,0,0,0,0",
}
# what the Tahoe look uses, if nothing was saved
MAC_FONTS = {
    ("General", "font"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "menuFont"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "toolBarFont"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "taskbarFont"): "SF Pro Text,10,-1,5,50,0,0,0,0,0",
    ("General", "smallestReadableFont"): "SF Pro Text,8,-1,5,50,0,0,0,0,0",
    ("WM", "activeFont"): "SF Pro Display,11,-1,5,63,0,0,0,0,0",
}

# Kvantum (draws every Qt app): Tahoe's own theme with storybook colors.
# Light: cream paper, plum accent. Dark: dusky plum night.
KV_LIGHT = {
    "window.color": "#fbf3e6F2", "inactive.window.color": "#fbf3e6F2",
    "base.color": "#fffbf4F5", "inactive.base.color": "#fffbf4F5",
    "alt.base.color": "#fdf6ecF5", "inactive.alt.base.color": "#fdf6ecF5",
    "button.color": "#fffbf4", "light.color": "#fffbf4", "mid.light.color": "#f3e8d8",
    "dark.color": "#cdb9a0", "mid.color": "#eadcc8",
    "highlight.color": "#6b4fa0", "inactive.highlight.color": "#6b4fa0",
    "text.color": "#3b2a4a", "inactive.text.color": "#7a6488",
    "window.text.color": "#3b2a4a", "inactive.window.text.color": "#7a6488",
    "button.text.color": "#3b2a4a", "disabled.text.color": "#3b2a4a74",
    "tooltip.base.color": "#fffbf4F2", "tooltip.text.color": "#3b2a4a",
    "highlight.text.color": "#ffffff", "inactive.highlight.text.color": "#3b2a4a",
    "link.color": "#6b4fa0", "link.visited.color": "#8a4a8a",
}
KV_DARK = {
    "window.color": "#2a223aF0", "inactive.window.color": "#2a223aF0",
    "base.color": "#2e2540F2", "inactive.base.color": "#2e2540F2",
    "alt.base.color": "#3a2f4eF2", "inactive.alt.base.color": "#2e253fF2",
    "button.color": "#5e4d78", "light.color": "#56466e", "mid.light.color": "#514267",
    "dark.color": "#1f1829", "mid.color": "#3e3253",
    "highlight.color": "#b79ce6", "inactive.highlight.color": "#b79ce6",
    "text.color": "#f6ece2", "inactive.text.color": "#b8a8c4",
    "window.text.color": "#f6ece2", "inactive.window.text.color": "#b8a8c4",
    "button.text.color": "#f6ece2", "disabled.text.color": "#b8a8c4",
    "tooltip.base.color": "#3a2f4eF0", "tooltip.text.color": "#f6ece2",
    "highlight.text.color": "#221a30", "inactive.highlight.text.color": "#f6ece2",
    "link.color": "#c9b4f0", "link.visited.color": "#e4aad2",
}
# the theme's pictures (buttons, checkboxes, sliders, tabs): Mac blue becomes plum
SVG_LIGHT = {
    "#0860f2": "#6b4fa0", "#195edc": "#6b4fa0", "#315bef": "#6b4fa0", "#3484e2": "#6b4fa0",
    "#0852ce": "#5b4190", "#5294e2": "#8a6ebe", "#597bf2": "#8a6ebe", "#3daee9": "#8a6ebe",
    "#f5f5f5": "#fbf3e6", "#f2f2f2": "#f6ebdc", "#f9f9f9": "#fdf6ec", "#f6f6f6": "#faf0e2",
    "#f0f0f0": "#f5eadb", "#fefeff": "#fffbf4",
}
SVG_DARK = {
    "#315bef": "#b79ce6", "#195edc": "#9d80d0", "#195dda": "#9d80d0", "#3776e8": "#b79ce6",
    "#5294e2": "#c9b4f0", "#3daee9": "#c9b4f0", "#a0b4f8": "#b79ce6",
    "#2a2a2a": "#2a223a", "#333333": "#3a2f4e", "#242424": "#241c32", "#252525": "#251d33",
    "#4f4f4f": "#4d3f63", "#656565": "#5e4d78", "#3c3c3c": "#3e3253", "#202020": "#1f1829",
    "#5a5a5a": "#56466e", "#555555": "#514267", "#707070": "#6c5a86", "#393939": "#3a2f4e",
    "#2e2e2e": "#2e253f", "#dfdfdf": "#f0e4da", "#dedede": "#f6ece2",
}

# The Tahoe Shell's light/dark switcher names its colors and Kvantum themes itself;
# these swaps make it pick the storybook ones (and back on "off").
SWITCH_SWAPS = [
    ('KVANTUM_THEME_LIGHT = "mac-tahoe-liquid-kde"', 'KVANTUM_THEME_LIGHT = "mac-tahoe-liquid-kdeStorybook"'),
    ('KVANTUM_THEME_DARK = "mac-tahoe-liquid-kdeDark"', 'KVANTUM_THEME_DARK = "mac-tahoe-liquid-kdeStorybookDark"'),
    ('"mac-tahoe-liquid-kdeFinder" + (', '"mac-tahoe-liquid-kdeStorybookFinder" + ('),
    ('r"^mac-tahoe-liquid-kdeFinder(?:Dark)?=dolphin$"', 'r"^mac-tahoe-liquid-kdeStorybookFinder(?:Dark)?=dolphin$"'),
    ('scheme, plasma = "MacTahoeLiquidKdeDark", "MacTahoeLiquidKde-Dark"',
     'scheme, plasma = "StorybookDark", "StorybookLiquidKde-Dark"'),
    ('scheme, plasma = "MacTahoeLiquidKdeLight", "MacTahoeLiquidKde-Light"',
     'scheme, plasma = "StorybookLight", "StorybookLiquidKde-Light"'),
    ('laf, icon, cursor = LAF_DARK, "MacTahoeLiquidKde-Icons-dark",',
     'laf, icon, cursor = LAF_DARK, "Storybook-Icons-dark",'),
    ('laf, icon, cursor = LAF_LIGHT, "MacTahoeLiquidKde-Icons",',
     'laf, icon, cursor = LAF_LIGHT, "Storybook-Icons",'),
    ('family = "MacGoldenGate" if window_control_style() == "glassy" else "MacTahoe"',
     'family = "Storybook"'),
    ('opposite = ("MacTahoeLiquidKdeLight" if mode == "dark"', 'opposite = ("StorybookLight" if mode == "dark"'),
    ('else "MacTahoeLiquidKdeDark")', 'else "StorybookDark")'),
    ('DEFAULT_WALLPAPER = "MacTahoe"', f'DEFAULT_WALLPAPER = "{WALLPAPER}"'),
]


def log(msg):
    print(f"storybook: {msg}", flush=True)


def enabled():
    return not OFF.exists()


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
    subprocess.run(["kwriteconfig6", "--file", str(path), *groups, "--key", key, *tail], check=False)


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
def install_files():
    changed = []
    for f in (HERE / "fonts").glob("*.ttf"):
        if copy_if_changed(f, FONTS / f.name):
            changed.append("fonts")
    if "fonts" in changed:
        subprocess.run(["fc-cache", "-f", str(FONTS)], check=False)
    for f in HERE.glob("*.colors"):
        copy_if_changed(f, SCHEMES / f.name)
    # wallpaper packages: the day picture, and the night one in dark mode
    for pack, (day, night, title) in WALLPAPER_PACKS.items():
        if not (ART / day).is_file():
            continue
        wp = WALLPAPERS / pack
        meta = json.dumps({"KPlugin": {"Id": pack, "Name": title, "License": "CC-BY-SA-4.0",
                                       "Authors": [{"Name": "kali-looks (art made with ChatGPT)"}]}}, indent=1)
        if not (wp / "metadata.json").is_file() or (wp / "metadata.json").read_text() != meta:
            wp.mkdir(parents=True, exist_ok=True)
            (wp / "metadata.json").write_text(meta)
        copy_if_changed(ART / day, wp / "contents/images/1920x1080.jpg")
        copy_if_changed(ART / night, wp / "contents/images_dark/1920x1080.jpg")
        copy_if_changed(ART / day, wp / "contents/screenshot.jpg")
    # start-up splash (a look-and-feel package holding only a splash)
    splash = HERE / "splash"
    tmp = DATA / "storybook-splash-build"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(splash, tmp)
    (tmp / "contents/splash/images").mkdir(parents=True, exist_ok=True)
    for name in ("paper.jpg", "mochi-wave.png", "mochi-sleep.png", "mochi-tea.png", "mochi-lantern.png"):
        shutil.copyfile(ART / name, tmp / "contents/splash/images" / name)
    if sync_tree(tmp, LNF / SPLASH):
        changed.append("splash")
    shutil.rmtree(tmp, ignore_errors=True)
    # Pip, the desktop widget
    tmp = DATA / "storybook-pip-build"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(HERE / "pip", tmp)
    (tmp / "contents/images").mkdir(parents=True, exist_ok=True)
    for f in [*ART.glob("pip-*.png"), *ART.glob("mochi-*.png")]:
        shutil.copyfile(f, tmp / "contents/images" / f.name)
    if sync_tree(tmp, PLASMOIDS / PIP):
        changed.append("pip")
    shutil.rmtree(tmp, ignore_errors=True)
    # pictures the Reminders widget looks for
    for f in [*ART.glob("pip-*.png"), *ART.glob("mochi-*.png")]:
        copy_if_changed(f, SHARED_ART / f.name)
    # Terminal
    for f in (HERE / "konsole").iterdir():
        copy_if_changed(f, KONSOLE / f.name)
    if sb_icons.build():
        changed.append("icons")
    changed += sb_themes.build()
    if changed:
        log("installed " + ", ".join(dict.fromkeys(changed)))


def remove_files():
    shutil.rmtree(SHARED_ART, ignore_errors=True)   # Reminders goes back to "No Reminders"


# --- Kvantum: the storybook copies of Tahoe's Qt theme ----------------------------------------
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


# Tahoe's theme draws most surfaces as black or white at low opacity (grey glass).
# Storybook: the black tints become plum (so selections, hovers, buttons, fields and
# tabs turn lavender), the whites cream, and windows and menus become nearly opaque paper.
SVG_TINTS = {
    "light": [("fill:#000000", "fill:#5b3f96"), ("stop-color:#000000", "stop-color:#3b2763"),
              ("fill:#ffffff", "fill:#fffaf2"),
              ("fill:#ffffff;opacity:0.75", "fill:#fbf3e6;opacity:0.96"),
              ("fill:#fffaf2;opacity:0.75", "fill:#fbf3e6;opacity:0.96"),
              ("opacity:.55;fill:#fffaf2", "opacity:.97;fill:#fffaf2"),
              ("opacity:.55;display:inline;fill:#fffaf2", "opacity:.97;display:inline;fill:#fffaf2")],
    "dark": [("fill:#ffffff", "fill:#e7dbf7"), ("fill:#000000", "fill:#140c20"),
             ("stop-color:#000000", "stop-color:#140c20")],
}
TEXT_SWAPS = {
    "light": {"#333333": "#3b2a4a", "#242424": "#3b2763", "#666666": "#7a6488", "#343434": "#3b2763"},
    "dark": {"#dedede": "#f6ece2", "#bfbfbf": "#b8a8c4"},
}


def recolor_svg(text, swaps, tints=()):
    for old, new in swaps.items():
        text = re.sub(re.escape(old), new, text, flags=re.I)
    for old, new in tints:
        text = text.replace(old, new)
    return text


def kvantum(tree):
    kv = Path(tree) / "Kvantum"
    made = 0
    # (storybook name, source dir, source name, colors, svg swaps)
    for name, src_dir, src_name, colors, swaps in (
        ("mac-tahoe-liquid-kdeStorybook", KVANTUM_SRC, "mac-tahoe-liquid-kde", KV_LIGHT, SVG_LIGHT),
        ("mac-tahoe-liquid-kdeStorybookDark", KVANTUM_SRC, "mac-tahoe-liquid-kdeDark", KV_DARK, SVG_DARK),
        ("mac-tahoe-liquid-kdeStorybookFinder", kv / "mac-tahoe-liquid-kdeFinder", "mac-tahoe-liquid-kdeFinder", KV_LIGHT, SVG_LIGHT),
        ("mac-tahoe-liquid-kdeStorybookFinderDark", kv / "mac-tahoe-liquid-kdeFinderDark", "mac-tahoe-liquid-kdeFinderDark", KV_DARK, SVG_DARK),
    ):
        cfg, svg = src_dir / (src_name + ".kvconfig"), src_dir / (src_name + ".svg")
        if not (cfg.is_file() and svg.is_file()):
            continue
        dst = kv / name
        dst.mkdir(parents=True, exist_ok=True)
        mode = "dark" if name.endswith("Dark") else "light"
        new_cfg = recolor_kvconfig(cfg.read_text(), colors)
        for a, b in TEXT_SWAPS[mode].items():
            new_cfg = re.sub(re.escape(a), b, new_cfg, flags=re.I)
        new_cfg = new_cfg.replace("text.shadow=true", "text.shadow=false")
        new_svg = recolor_svg(svg.read_text(), swaps, SVG_TINTS[mode])
        for path, text in ((dst / (name + ".kvconfig"), new_cfg), (dst / (name + ".svg"), new_svg)):
            if not path.exists() or path.read_text() != text:
                path.write_text(text)
                made += 1
    if made:
        log("Kvantum: storybook themes built")


def kvantum_choose(tree, on, dark):
    chooser = Path(tree) / "Kvantum/kvantum.kvconfig"
    if not chooser.exists():
        return
    base = "mac-tahoe-liquid-kdeStorybook" if on else "mac-tahoe-liquid-kde"
    finder = "mac-tahoe-liquid-kdeStorybookFinder" if on else "mac-tahoe-liquid-kdeFinder"
    theme = base + ("Dark" if dark else "")
    text = chooser.read_text()
    text = re.sub(r"(?m)^theme=.*$", f"theme={theme}", text) if re.search(r"(?m)^theme=", text) \
        else text.replace("[General]", f"[General]\ntheme={theme}", 1)
    text = re.sub(r"(?m)^mac-tahoe-liquid-kde(Storybook)?Finder(Dark)?=dolphin$",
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
    for (group, key), value in FONT_KEYS.items():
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
    if not SWITCH.is_file():
        return False
    text = SWITCH.read_text()
    # an older Storybook changed only part of some lines; and the wallpaper it names may differ
    new = text.replace('scheme, plasma = "StorybookDark", "MacTahoeLiquidKde-Dark"',
                       'scheme, plasma = "MacTahoeLiquidKdeDark", "MacTahoeLiquidKde-Dark"')
    new = new.replace('scheme, plasma = "StorybookLight", "MacTahoeLiquidKde-Light"',
                      'scheme, plasma = "MacTahoeLiquidKdeLight", "MacTahoeLiquidKde-Light"')
    new = re.sub(r'DEFAULT_WALLPAPER = "Storybook[A-Za-z]*"', 'DEFAULT_WALLPAPER = "MacTahoe"', new)
    for mac, story in SWITCH_SWAPS:
        new = new.replace(mac, story) if on else new.replace(story, mac)
    if new != text:
        SWITCH.write_text(new)
        log("light/dark switch " + ("follows the storybook colors" if on else "back to Mac colors"))
        return True
    return False


# --- wallpaper, lock screen, splash, Terminal -------------------------------------------------
WALL_URL = f"file://{WALLPAPERS / WALLPAPER}/"


def is_ours(url):
    return bool(re.search(WALL_RX, url or ""))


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
    """Before Plasma starts: every desktop and the lock screen get the storybook picture
    the first time (one you pick yourself afterwards stays), and get back what they
    had on "off"."""
    tree = Path(tree)
    rc = tree / "plasma-org.kde.plasma.desktop-appletsrc"
    lock = tree / "kscreenlockerrc"
    if on and not st.get("wallpaper_done"):
        if rc.exists():
            olds = wallpaper_images(rc)
            if olds:
                st["wallpaper"] = olds[0]
            set_wallpaper_images(rc, WALL_URL)
        st["lock"] = kread(lock, "Greeter][Wallpaper][org.kde.image][General", "Image")
        kwrite(lock, "Greeter", "WallpaperPlugin", "org.kde.image")
        kwrite(lock, "Greeter][Wallpaper][org.kde.image][General", "Image", WALL_URL)
        st["wallpaper_done"] = True
        log("wallpaper and lock screen: storybook")
    elif not on and st.get("wallpaper_done"):
        old = st.get("wallpaper") or "file://" + str(WALLPAPERS / "MacTahoe") + "/"
        if rc.exists():
            set_wallpaper_images(rc, old, only=WALL_RX)
        if is_ours(kread(lock, "Greeter][Wallpaper][org.kde.image][General", "Image")):
            kwrite(lock, "Greeter][Wallpaper][org.kde.image][General", "Image",
                   st.get("lock") or str(WALLPAPERS / "MacTahoe") + "/")
        for k in ("wallpaper_done", "wallpaper", "lock"):
            st.pop(k, None)


def look_themes(tree, on, dark):
    """Icons, title bars and Plasma style (the Tahoe switcher writes the same keys)."""
    v = "Dark" if dark else "Light"
    tree = Path(tree)
    if on:
        icon, deco, plasma = ("Storybook-Icons-dark" if dark else "Storybook-Icons",
                              f"StorybookLiquidKde-{v}", f"StorybookLiquidKde-{v}")
    else:
        icon, deco, plasma = ("MacTahoeLiquidKde-Icons-dark" if dark else "MacTahoeLiquidKde-Icons",
                              f"MacTahoeLiquidKde-{v}", f"MacTahoeLiquidKde-{v}")
    kwrite(tree / "kdeglobals", "Icons", "Theme", icon)
    kwrite(tree / "kwinrc", "org.kde.kdecoration2", "library", "org.kde.kwin.aurorae")
    kwrite(tree / "kwinrc", "org.kde.kdecoration2", "theme", f"__aurorae__svg__{deco}")
    kwrite(tree / "plasmarc", "Theme", "name", plasma)
    return icon, plasma


# The Dock draws Finder, Settings, Notes, Photos, Music, Calendar, Mail, Store and Video
# from its own bundled pictures, not the icon theme: those get storybook ones too.
DOCK_ICONS = PLASMOIDS / "org.kde.mac.tahoe.liquid.taskmanager/contents/icons"
DOCK_BACKUP = DATA / "storybook-dock-icons"
DOCK_ROLES = {"files": "app-finder", "settings": "app-settings", "notes": "app-notes",
              "photos": "role-photos", "music": "role-music", "calendar": "role-calendar",
              "mail": "role-mail", "store": "role-store", "video": "role-video"}
OURS = "<!-- kali-looks storybook -->"


def dock_icons(on):
    import base64
    changed = 0
    for variant in ("light", "dark"):
        for role, pic in DOCK_ROLES.items():
            f = DOCK_ICONS / variant / f"{role}.svg"
            src = HERE / "art/icons" / f"{pic}.png"
            if not f.is_file():
                continue
            text = f.read_text(errors="replace")
            mine = OURS in text
            back = DOCK_BACKUP / variant / f"{role}.svg"
            if on and src.is_file():
                if not mine:
                    back.parent.mkdir(parents=True, exist_ok=True)
                    back.write_text(text)
                orig = text if not mine else back.read_text()
                m = re.search(r'viewBox="([^"]+)"', orig)
                vb = m.group(1) if m else "0 0 256 256"
                x, y, w, h = (float(v) for v in vb.replace(",", " ").split())
                pw = re.search(r'<svg[^>]*?\swidth="([^"]+)"', orig)
                ph = re.search(r'<svg[^>]*?\sheight="([^"]+)"', orig)
                b64 = base64.b64encode(src.read_bytes()).decode()
                svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                       f'width="{pw.group(1) if pw else 256}" height="{ph.group(1) if ph else 256}" viewBox="{vb}">{OURS}'
                       f'<image x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" '
                       f'xlink:href="data:image/png;base64,{b64}" href="data:image/png;base64,{b64}"/></svg>\n')
                if text != svg:
                    f.write_text(svg)
                    changed += 1
            elif not on and mine and back.is_file():
                f.write_text(back.read_text())
                changed += 1
    if changed:
        log(f"Dock pictures: {'storybook' if on else 'Mac'} ({changed})")


# Tahoe's menu bar, status menus, Control Center and notifications (the controlcenter
# widget), Launchpad and kali-looks' menu bar extras name SF Pro and Mac blue in their
# QML. Storybook: Nunito text, Fredoka for big numbers, plum instead of blue, and
# cream Control Center tiles instead of 18% white glass. Originals are kept to put back.
QML_PLASMOIDS = ("org.kde.mac-tahoe-liquid-kde.controlcenter", "org.kde.mac-tahoe-liquid-kde.launcher",
                 "org.kde.mac.tahoe.liquid.taskmanager",
                 "org.kalilooks.tahoe.claudeusage", "org.kalilooks.tahoe.focustimer",
                 "org.kalilooks.tahoe.inputmenu")
QML_SWAPS = [
    ('"SF Pro Text"', '"Nunito"'), ('"SF Pro Display"', '"Fredoka"'),
    ("#008aff", "#6b4fa0"), ("#0a84ff", "#8a6ebe"),
    # the Dock's Finder, Settings, Notes, Photos... pictures are built into its binary;
    # ask the icon theme for the storybook ones instead (icons.py names them)
    ("|| backend.dockRoleIcon(dockRole, darkDockIcons))",
     '|| (["files", "settings", "notes", "photos", "music", "calendar", "mail", "store", "video"]'
     '.indexOf(dockRole) >= 0 ? "storybook-dock-" + dockRole : backend.dockRoleIcon(dockRole, darkDockIcons)))'),
    # Launchpad's Dock button
    ("readonly property var dockButtonIcon: Plasmoid.icon", 'readonly property var dockButtonIcon: "storybook-launchpad"'),
    ("color: tile.lightMode ? Qt.rgba(1, 1, 1, glassSettings.lightOpacity >= 0 ? glassSettings.lightOpacity : tile.lightFallback)",
     "color: tile.lightMode ? Qt.rgba(1, 0.975, 0.94, Math.max(0.7, glassSettings.lightOpacity >= 0 ? glassSettings.lightOpacity : tile.lightFallback))"),
]
QML_BACKUP = DATA / "storybook-qml"


def qml_touch(on, st):
    done = st.setdefault("qml", {})
    n = 0
    for pid in QML_PLASMOIDS:
        root = PLASMOIDS / pid
        for f in [*root.rglob("*.qml"), *root.rglob("*.js")] if root.is_dir() else []:
            key = str(f.relative_to(PLASMOIDS))
            text = f.read_text(errors="replace")
            back = QML_BACKUP / key
            if on:
                if key in done and hashlib.sha1(text.encode()).hexdigest() == done[key]:
                    continue                      # still ours
                new = text
                for a, b in QML_SWAPS:
                    new = new.replace(a, b)
                if new == text:
                    done.pop(key, None)
                    continue
                back.parent.mkdir(parents=True, exist_ok=True)
                back.write_text(text)             # the current (Tahoe / kali-looks) version
                f.write_text(new)
                done[key] = hashlib.sha1(new.encode()).hexdigest()
                n += 1
            elif key in done:
                if back.is_file() and hashlib.sha1(text.encode()).hexdigest() == done[key]:
                    f.write_text(back.read_text())
                    n += 1
                done.pop(key, None)
    if not on:
        st.pop("qml", None)
    if n:
        log(f"menu bar and Control Center: {'storybook' if on else 'Mac'} ({n} files)")


# The Tahoe Dock (compiled; its QML is inside its plugin) draws Finder, Settings, Photos...
# with built-in Mac pictures while "macOSDockIcons" is on. Off, it uses the icon theme:
# the storybook icons.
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
    """The Dock's Launchpad gets the storybook grid tile (the file is this look's own)."""
    f = LAUNCHPAD
    if not f.exists():
        return
    text = f.read_text()
    m = re.search(r"(?m)^Icon=(.*)$", text)
    cur = m.group(1) if m else ""
    if on and cur != "storybook-launchpad":
        st["launchpad_icon"] = cur
        f.write_text(re.sub(r"(?m)^Icon=.*$", "Icon=storybook-launchpad", text))
    elif not on and cur == "storybook-launchpad":
        f.write_text(re.sub(r"(?m)^Icon=.*$", "Icon=" + (st.pop("launchpad_icon", "") or "view-app-grid"), text))


def splash(tree, on):
    rc = Path(tree) / "ksplashrc"
    if on:
        kwrite(rc, "KSplash", "Engine", "KSplashQML")
        kwrite(rc, "KSplash", "Theme", SPLASH)
    elif kread(rc, "KSplash", "Theme") == SPLASH:
        kwrite(rc, "KSplash", "Theme")


def terminal(tree, on):
    rc = Path(tree) / "konsolerc"
    if on:
        kwrite(rc, "Desktop Entry", "DefaultProfile", "Storybook.profile")
    elif kread(rc, "Desktop Entry", "DefaultProfile") == "Storybook.profile":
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


PLACE_PIP = """(function () {
    if (knownWidgetTypes.indexOf("PIP") < 0) { print("not ready"); return; }
    const desk = Array.from(desktops()).find(d => d.screen === 0);
    if (!desk) { print("not ready"); return; }
    if (desk.widgets().some(w => w.type === "PIP")) { print("there"); return; }
    const g = screenGeometry(0);
    // bottom left, clear of the Dock in the middle
    desk.addWidget("PIP", 56, g.height - 300, 170, 200);
    print("placed");
})();""".replace("PIP", PIP)

REMOVE_PIP = """desktops().forEach(function (d) {
    d.widgets().forEach(function (w) { if (w.type === "PIP") w.remove(); });
});""".replace("PIP", PIP)

TINT_JS = """desktops().forEach(function (d) {
    d.widgets().forEach(function (w) {
        if (w.type !== "org.kalilooks.widget.reminders") return;
        w.currentConfigGroup = ["General"];
        if (w.readConfig("listColor", "blue") === "FROM") w.writeConfig("listColor", "TO");
    });
});"""


def tint_reminders(on):
    a, b = ("blue", "plum") if on else ("plum", "blue")
    plasma_js(TINT_JS.replace("FROM", a).replace("TO", b))


WALL_JS = """desktops().forEach(function (d) {
    if (d.screen < 0) return;
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "URL");
});"""


def place_pip():
    tree = (HOME / ".config").resolve()
    mark = tree / PIP_PLACED
    if mark.exists() or not (PLASMOIDS / PIP).is_dir():
        return
    import time
    for _ in range(40):
        out = plasma_js(PLACE_PIP)
        if out in ("placed", "there"):
            mark.write_text("")
            log("Pip is on the desktop")
            return
        time.sleep(1.5)


def live_tree():
    """The running session's config tree (this look's)."""
    import os
    return Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config").resolve()


def apply_live(on):
    tree = live_tree()
    st = load_state()
    dark = is_dark(tree)
    # remember the wallpapers first: the Tahoe switcher below may already put Pip's lake up
    if on and not st.get("wallpaper_done"):
        rc = tree / "plasma-org.kde.plasma.desktop-appletsrc"
        olds = wallpaper_images(rc) if rc.exists() else []
        st["wallpaper"] = olds[0] if olds else ""
        st["lock"] = kread(tree / "kscreenlockerrc", "Greeter][Wallpaper][org.kde.image][General", "Image")
        st["wallpaper_done"] = True
        save_state(st)
    if on:
        install_files()
    if on:
        kvantum(tree)
    patch_switch(on)
    fonts(tree, on, st)
    splash(tree, on)
    terminal(tree, on)
    icon, plasma = look_themes(tree, on, dark)
    launchpad(on, st)
    dock_icons(False)
    qml_touch(on, st)
    # colors and Kvantum, live, through the Tahoe switcher (it now names the right ones)
    mode = "dark" if dark else "light"
    if SWITCH.is_file():
        subprocess.run([sys.executable, str(SWITCH), mode], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    else:
        name = ("StorybookDark" if dark else "StorybookLight") if on else \
               ("MacTahoeLiquidKdeDark" if dark else "MacTahoeLiquidKdeLight")
        subprocess.run(["plasma-apply-colorscheme", name], check=False)
    kvantum_choose(tree, on, dark)
    if Path(CHANGEICONS).exists():
        subprocess.run([CHANGEICONS, icon], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["plasma-apply-desktoptheme", plasma], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # fonts reach running apps
    subprocess.run(["dbus-send", "--session", "--type=signal", "/KGlobalSettings",
                    "org.kde.KGlobalSettings.notifyChange", "int32:1", "int32:0"], check=False)
    # wallpaper on every screen, and the lock screen
    if on:
        plasma_js(WALL_JS.replace("URL", WALL_URL))
        kwrite(tree / "kscreenlockerrc", "Greeter][Wallpaper][org.kde.image][General", "Image", WALL_URL)
        (tree / PIP_PLACED).unlink(missing_ok=True)
        place_pip()
        tint_reminders(True)
        st["reminders_tinted"] = True
        dock_mac_icons_live(True, st)
        # window titles in Fredoka now, not at the next login
        q = qdbus()
        if q:
            subprocess.run([q, "org.kde.KWin", "/KWin", "reconfigure"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        old = st.get("wallpaper") or "file://" + str(WALLPAPERS / "MacTahoe") + "/"
        if st.get("wallpaper_done"):
            plasma_js(WALL_JS.replace("URL", old))
            kwrite(tree / "kscreenlockerrc", "Greeter][Wallpaper][org.kde.image][General", "Image",
                   st.get("lock") or str(WALLPAPERS / "MacTahoe") + "/")
        for k in ("wallpaper_done", "wallpaper", "lock"):
            st.pop(k, None)
        plasma_js(REMOVE_PIP)
        tint_reminders(False)
        st.pop("reminders_tinted", None)
        dock_mac_icons_live(False, st)
        q = qdbus()
        if q:
            subprocess.run([q, "org.kde.KWin", "/KWin", "reconfigure"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        remove_files()
    save_state(st)


def before_session(tree):
    st = load_state()
    on = enabled()
    if on:
        install_files()
        kvantum(tree)
    patch_switch(on)
    dark = is_dark(tree)
    if on:
        apply_scheme_offline(tree, "StorybookDark" if dark else "StorybookLight")
    elif kread(Path(tree) / "kdeglobals", "General", "ColorScheme").startswith("Storybook"):
        apply_scheme_offline(tree, "MacTahoeLiquidKdeDark" if dark else "MacTahoeLiquidKdeLight")
    kvantum_choose(tree, on, dark)
    look_themes(tree, on, dark)
    launchpad(on, st)
    dock_icons(False)
    qml_touch(on, st)
    dock_mac_icons_file(tree, on, st)
    fonts(tree, on, st)
    wallpaper_files(tree, on, st)
    splash(tree, on)
    terminal(tree, on)
    if not on:
        remove_files()
    save_state(st)


def main():
    args = sys.argv[1:]
    if args == ["--live"]:
        if enabled():
            place_pip()
            st = load_state()
            if not st.get("reminders_tinted"):     # once; a color you pick yourself stays
                tint_reminders(True)
                st["reminders_tinted"] = True
                save_state(st)
        return
    if args == ["status"]:
        print("on" if enabled() else "off")
        return
    if args in (["on"], ["off"]):
        on = args[0] == "on"
        if on:
            OFF.unlink(missing_ok=True)
        else:
            DATA.mkdir(parents=True, exist_ok=True)
            OFF.write_text("")
        apply_live(on)
        print(f"Storybook is {args[0]}. Window titles and the menu bar's font change fully at your next login.")
        return
    if len(args) != 1:
        sys.exit(__doc__)
    before_session(args[0])


if __name__ == "__main__":
    main()

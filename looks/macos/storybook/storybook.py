#!/usr/bin/env python3
"""kali-looks: the Storybook touch for the macOS Tahoe look.

Keeps everything Mac (menu bar, Dock, Launchpad, Control Center, glass, window buttons)
and dresses it in the storybook style: Pip and his lake as the wallpaper (a night
picture in dark mode), the lock screen and a start-up splash with Pip, cream-and-plum
colors in every app (light and dark), Fredoka window titles over Nunito text, a
storybook Terminal, Pip on the desktop, and Pip napping in an empty Reminders list.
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
WALLPAPER = "Storybook"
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
    "window.color": "#fbf3e68C", "inactive.window.color": "#fbf3e68C",
    "base.color": "#fffbf48C", "inactive.base.color": "#fffbf48C",
    "alt.base.color": "#fdf6ec8C", "inactive.alt.base.color": "#fdf6ec8C",
    "button.color": "#fffbf4", "light.color": "#fffbf4", "mid.light.color": "#f3e8d8",
    "dark.color": "#cdb9a0", "mid.color": "#eadcc8",
    "highlight.color": "#6b4fa0", "inactive.highlight.color": "#6b4fa0",
    "text.color": "#3b2a4a", "inactive.text.color": "#7a6488",
    "window.text.color": "#3b2a4a", "inactive.window.text.color": "#7a6488",
    "button.text.color": "#3b2a4a", "disabled.text.color": "#3b2a4a74",
    "tooltip.base.color": "#fffbf48C", "tooltip.text.color": "#3b2a4a",
    "highlight.text.color": "#ffffff", "inactive.highlight.text.color": "#3b2a4a",
    "link.color": "#6b4fa0", "link.visited.color": "#8a4a8a",
}
KV_DARK = {
    "window.color": "#2a223a8C", "inactive.window.color": "#2a223a8C",
    "base.color": "#2a223a8C", "inactive.base.color": "#2a223a8C",
    "alt.base.color": "#3a2f4e8C", "inactive.alt.base.color": "#2e253f8C",
    "button.color": "#5e4d78", "light.color": "#56466e", "mid.light.color": "#514267",
    "dark.color": "#1f1829", "mid.color": "#3e3253",
    "highlight.color": "#b79ce6", "inactive.highlight.color": "#b79ce6",
    "text.color": "#f6ece2", "inactive.text.color": "#b8a8c4",
    "window.text.color": "#f6ece2", "inactive.window.text.color": "#b8a8c4",
    "button.text.color": "#f6ece2", "disabled.text.color": "#b8a8c4",
    "tooltip.base.color": "#3a2f4e8C", "tooltip.text.color": "#f6ece2",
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
    ('scheme, plasma = "MacTahoeLiquidKdeDark"', 'scheme, plasma = "StorybookDark"'),
    ('scheme, plasma = "MacTahoeLiquidKdeLight"', 'scheme, plasma = "StorybookLight"'),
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
    # wallpaper package: the day picture, and the night one in dark mode
    wp = WALLPAPERS / WALLPAPER
    copy_if_changed(HERE / "wallpaper/metadata.json", wp / "metadata.json")
    copy_if_changed(ART / "day.jpg", wp / "contents/images/1920x1080.jpg")
    copy_if_changed(ART / "night.jpg", wp / "contents/images_dark/1920x1080.jpg")
    copy_if_changed(ART / "day.jpg", wp / "contents/screenshot.jpg")
    # start-up splash (a look-and-feel package holding only a splash)
    splash = HERE / "splash"
    tmp = DATA / "storybook-splash-build"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(splash, tmp)
    (tmp / "contents/splash/images").mkdir(parents=True, exist_ok=True)
    for name in ("paper.jpg", "pip-wave.png", "pip-sleep.png", "pip-tea.png", "pip-lantern.png"):
        shutil.copyfile(ART / name, tmp / "contents/splash/images" / name)
    if sync_tree(tmp, LNF / SPLASH):
        changed.append("splash")
    shutil.rmtree(tmp, ignore_errors=True)
    # Pip, the desktop widget
    tmp = DATA / "storybook-pip-build"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(HERE / "pip", tmp)
    (tmp / "contents/images").mkdir(parents=True, exist_ok=True)
    for f in ART.glob("pip-*.png"):
        shutil.copyfile(f, tmp / "contents/images" / f.name)
    if sync_tree(tmp, PLASMOIDS / PIP):
        changed.append("pip")
    shutil.rmtree(tmp, ignore_errors=True)
    # pictures the Reminders widget looks for
    for f in ART.glob("pip-*.png"):
        copy_if_changed(f, SHARED_ART / f.name)
    # Terminal
    for f in (HERE / "konsole").iterdir():
        copy_if_changed(f, KONSOLE / f.name)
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


def recolor_svg(text, swaps):
    for old, new in swaps.items():
        text = re.sub(re.escape(old), new, text, flags=re.I)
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
        new_cfg = recolor_kvconfig(cfg.read_text(), colors)
        new_svg = recolor_svg(svg.read_text(), swaps)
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
    new = text
    for mac, story in SWITCH_SWAPS:
        new = new.replace(mac, story) if on else new.replace(story, mac)
    if new != text:
        SWITCH.write_text(new)
        log("light/dark switch " + ("follows the storybook colors" if on else "back to Mac colors"))
        return True
    return False


# --- wallpaper, lock screen, splash, Terminal -------------------------------------------------
WALL_URL = f"file://{WALLPAPERS / WALLPAPER}/"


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
        if only is None or re.search(r"/wallpapers/" + only + r"/?$", lines[i]):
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
        log("wallpaper and lock screen: Pip's lake")
    elif not on and st.get("wallpaper_done"):
        old = st.get("wallpaper") or "file://" + str(WALLPAPERS / "MacTahoe") + "/"
        if rc.exists():
            set_wallpaper_images(rc, old, only=WALLPAPER)
        if kread(lock, "Greeter][Wallpaper][org.kde.image][General", "Image").rstrip("/") == WALL_URL.rstrip("/"):
            kwrite(lock, "Greeter][Wallpaper][org.kde.image][General", "Image",
                   st.get("lock") or str(WALLPAPERS / "MacTahoe") + "/")
        for k in ("wallpaper_done", "wallpaper", "lock"):
            st.pop(k, None)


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

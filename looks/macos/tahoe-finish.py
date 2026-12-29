#!/usr/bin/env python3
"""kali-looks: brings the macOS Tahoe look in line with the real macOS 26 Tahoe.

Runs before every Tahoe session (Plasma isn't running yet) and after setup. Each
step checks first and changes nothing when it's already right.

  tahoe-finish.py <look config tree>
  tahoe-finish.py --live      once the session is up (after-start)
  tahoe-finish.py --screens   when screens change (kali-looks-tahoe-screens.path)
  tahoe-finish.py --wallpaper when a wallpaper changes (kali-looks-tahoe-wallpaper.path)
  tahoe-finish.py --scale     when the display scale changes (kali-looks-tahoe-scale.path)
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
PLASMOIDS = HOME / ".local/share/plasma/plasmoids"
MARK = "kali-looks"


def log(msg):
    print(f"tahoe-finish: {msg}")


# --- small KDE config (INI) editor that keeps everything it doesn't touch ----------------
class KConfig:
    def __init__(self, path):
        self.path = Path(path)
        self.groups = []  # [header, [lines]]
        cur = ["", []]
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.startswith("[") and line.rstrip().endswith("]"):
                self.groups.append(cur)
                cur = [line.rstrip(), []]
            else:
                cur[1].append(line)
        self.groups.append(cur)
        self.changed = False

    def save(self):
        if not self.changed:
            return False
        out = []
        for header, lines in self.groups:
            if header:
                out.append(header)
            while lines and lines[-1] == "":
                lines = lines[:-1]
            out.extend(lines)
            if header:
                out.append("")
        self.path.write_text("\n".join(out).rstrip("\n") + "\n", encoding="utf-8")
        return True

    @staticmethod
    def header(*names):
        return "".join(f"[{n}]" for n in names)

    def find(self, *names):
        h = self.header(*names)
        for g in self.groups:
            if g[0] == h:
                return g
        return None

    def get(self, names, key, default=None):
        g = self.find(*names)
        if g:
            for line in g[1]:
                if line.startswith(key + "="):
                    return line[len(key) + 1:]
        return default

    def set(self, names, key, value):
        g = self.find(*names)
        if g is None:
            g = [self.header(*names), []]
            self.groups.append(g)
        for i, line in enumerate(g[1]):
            if line.startswith(key + "="):
                if line != f"{key}={value}":
                    g[1][i] = f"{key}={value}"
                    self.changed = True
                return
        g[1].append(f"{key}={value}")
        self.changed = True

    def remove_tree(self, *names):
        prefix = self.header(*names)
        keep = [g for g in self.groups if not (g[0] == prefix or g[0].startswith(prefix + "["))]
        if len(keep) != len(self.groups):
            self.groups = keep
            self.changed = True

    def children(self, *names):
        """ids of [names][N] groups, direct children only"""
        pat = re.compile(re.escape(self.header(*names)) + r"\[(\d+)\]$")
        return [int(m.group(1)) for g in self.groups if (m := pat.match(g[0]))]

    def max_id(self):
        ids = [0]
        for g in self.groups:
            ids += [int(x) for x in re.findall(r"\[(?:Containments|Applets)\]\[(\d+)\]", g[0])]
        return max(ids)


# --- the menu bar ------------------------------------------------------------------------
TAHOE = "org.kde.mac-tahoe-liquid-kde."
GLOBALMENU = "org.kde.mac.tahoe.liquid.globalmenu"
TRAY = "org.kde.plasma.systemtray"
SPOTLIGHT = "org.kalilooks.tahoe.spotlight"
# EN / AR, as a Mac's input menu; hidden while there's only one keyboard layout
INPUT_MENU = "org.kalilooks.tahoe.inputmenu"
# Claude's 5-hour usage and time left ("19% · 2h 52m"), right after the tray's Claude icon;
# hidden while Claude Code isn't signed in
CLAUDE_USAGE = "org.kalilooks.tahoe.claudeusage"
# CPU and RAM in use, always there; click for Activity Monitor
SYSLOAD = "org.kalilooks.tahoe.sysload"
# the Command Center's Focus (Pomodoro) countdown ("◔ 24:12"), shown only while a period is on
FOCUS_TIMER = "org.kalilooks.tahoe.focustimer"
SPACER = "org.kde.plasma.panelspacer"
CLOCK = "org.kde.plasma.digitalclock"
# Not in a real Tahoe menu bar: the Acrylic Glass settings button and Bluetooth
# (it's in Control Center; macOS shows it in the bar only if you turn that on).
DROP = {TAHOE + "acrylicglass", TAHOE + "bluetooth"}
# Right side, as on a Mac: app icons, then Battery, Wi-Fi, Spotlight, Control Center
# (the clock follows). The notification banners' widget has no icon of its own here.
STATUS_ORDER = [FOCUS_TIMER, TRAY, CLAUDE_USAGE, SYSLOAD, INPUT_MENU, TAHOE + "notifications", TAHOE + "battery",
                TAHOE + "wifi", SPOTLIGHT, TAHOE + "controlcenter"]


def tray_widgets():
    ids = []
    for root in (Path("/usr/share/plasma/plasmoids"), PLASMOIDS):
        for meta in sorted(root.glob("*/metadata.json")):
            try:
                m = json.loads(meta.read_text())
            except (OSError, ValueError):
                continue
            if m.get("X-Plasma-NotificationArea") in ("true", True) or m.get("X-Plasma-NotificationAreaCategory"):
                ids.append(m.get("KPlugin", {}).get("Id") or meta.parent.name)
    # KDE's own tray widgets are built into plugins, metadata included
    for so in sorted(Path("/usr/lib/x86_64-linux-gnu/qt6/plugins/plasma/applets").glob("*.so")):
        try:
            if b"X-Plasma-NotificationArea" in so.read_bytes():
                ids.append(so.stem)
        except OSError:
            pass
    return list(dict.fromkeys(ids))


def menu_bars(cfg):
    bars = []
    for cid in cfg.children("Containments"):
        if cfg.get(["Containments", str(cid)], "plugin") != "org.kde.panel":
            continue
        plugins = {cfg.get(["Containments", str(cid), "Applets", str(a)], "plugin")
                   for a in cfg.children("Containments", str(cid), "Applets")}
        if GLOBALMENU in plugins:
            bars.append(cid)
    return bars


def fix_menu_bar(cfg, cid):
    c = ["Containments", str(cid)]
    applets = {a: cfg.get(c + ["Applets", str(a)], "plugin") for a in cfg.children(*c, "Applets")}
    order = [int(x) for x in (cfg.get(c + ["General"], "AppletOrder", "") or "").split(";") if x]
    order = [a for a in order if a in applets] + [a for a in applets if a not in order]

    for a, plugin in list(applets.items()):
        if plugin in DROP:
            cfg.remove_tree(*c, "Applets", str(a))
            del applets[a]
            order.remove(a)
            log(f"menu bar {cid}: removed {plugin.rsplit('.', 1)[-1]}")
    for plugin, name in ((SPOTLIGHT, "Spotlight"), (INPUT_MENU, "the input menu"),
                         (CLAUDE_USAGE, "Claude usage"), (SYSLOAD, "CPU and RAM"), (FOCUS_TIMER, "the Focus timer")):
        if plugin in applets.values():
            continue
        new = cfg.max_id() + 1
        cfg.set(c + ["Applets", str(new)], "immutability", "1")
        cfg.set(c + ["Applets", str(new)], "plugin", plugin)
        applets[new] = plugin
        order.append(new)
        log(f"menu bar {cid}: added {name}")

    # status items in macOS order, where the first of them sits now
    status = [a for p in STATUS_ORDER for a, q in applets.items() if q == p]
    if status:
        at = min(order.index(a) for a in status)
        rest = [a for a in order if a not in status]
        order = rest[:at] + status + rest[at:]
    cfg.set(c + ["General"], "AppletOrder", ";".join(map(str, order)))

    # The small gaps beside the clock are fixed-width. Without expanding=false they
    # stretch like the gap after the app menus, and the icons and clock end up a third
    # and two thirds of the way across the bar (seen on Ciel after a live setup).
    if status:
        first = order.index(min(status, key=order.index))
        for a in order[first:]:
            if applets.get(a) == SPACER:
                cfg.set(c + ["Applets", str(a), "Configuration", "General"], "expanding", "false")
    for a, plugin in applets.items():
        if plugin == CLOCK:
            # the menu bar's own font size (10 pt), not one scaled to the bar's height
            cfg.set(c + ["Applets", str(a), "Configuration", "Appearance"], "autoFontAndSize", "false")

    # A Mac's menu bar has no "Search" menu of its own (menu search lives in Help)
    for a, plugin in applets.items():
        if plugin == GLOBALMENU:
            cfg.set(c + ["Applets", str(a), "Configuration", "Appearance"], "enableMenuSearch", "false")

    # The tray holds app icons only (Steam, Discord, ...), all shown, no arrow:
    # no KDE or Windows 7 status widgets next to Tahoe's own Battery and Wi-Fi.
    for a, plugin in applets.items():
        if plugin != TRAY:
            continue
        t = c + ["Applets", str(a)]
        for sub in cfg.children(*t, "Applets"):
            cfg.remove_tree(*t, "Applets", str(sub))
        cfg.set(t + ["General"], "extraItems", "")
        # every tray widget counts as already seen, or Plasma adds its default ones back
        known = [k for k in (cfg.get(t + ["General"], "knownItems", "") or "").split(",") if k]
        cfg.set(t + ["General"], "knownItems", ",".join(known + [k for k in tray_widgets() if k not in known]))
        cfg.set(t + ["General"], "shownItems", "")
        cfg.set(t + ["General"], "showAllItems", "true")
        # App icons (Steam, Discord, ...) are never tucked away behind an arrow, as on a
        # Mac. Only widgets stay on the hidden list (the Tahoe Shell hides KDE's copies
        # of its own Wi-Fi and Battery there).
        widgets = set(tray_widgets())
        hidden = [h for h in (cfg.get(t + ["General"], "hiddenItems", "") or "").split(",") if h]
        cfg.set(t + ["General"], "hiddenItems", ",".join(h for h in hidden if h in widgets or h.startswith("org.kde.")))


def screen_count():
    """Screens X knows about right now (the session hook runs once X is up)."""
    try:
        out = subprocess.run(["xrandr", "--listmonitors"], capture_output=True, text=True, timeout=10).stdout
        m = re.match(r"Monitors:\s*(\d+)", out)
        return int(m.group(1)) if m else 0
    except (OSError, subprocess.SubprocessError):
        return 0


def menu_bar_every_screen(cfg, tree, screens):
    """A Mac has the menu bar on every screen (the Dock stays on the main one). Each
    extra bar is an exact copy of the main one, made before Plasma starts, so the
    Tahoe Shell's MenuBarSync finds them alike."""
    bars = menu_bars(cfg)
    if not bars or screens < 2:
        return
    on = {}
    for cid in bars:
        try:
            on.setdefault(int(cfg.get(["Containments", str(cid)], "lastScreen", "-1")), cid)
        except ValueError:
            pass
    main = on.get(0, min(bars))
    src = f"[Containments][{main}]"
    groups = [g for g in cfg.groups if g[0] == src or g[0].startswith(src + "[")]
    applet_ids = sorted({int(x) for g in groups for x in re.findall(r"\[Applets\]\[(\d+)\]", g[0])})
    rc = KConfig(Path(tree) / "plasmashellrc") if (Path(tree) / "plasmashellrc").exists() else None
    for screen in range(screens):
        if screen in on:
            continue
        nid = cfg.max_id() + 1
        ids = {main: nid}
        for a in applet_ids:
            ids[a] = nid + 1 + len(ids) - 1
        def remap_header(h):
            h = h.replace(src, f"[Containments][{nid}]", 1)
            return re.sub(r"\[Applets\]\[(\d+)\]", lambda m: f"[Applets][{ids.get(int(m.group(1)), int(m.group(1)))}]", h)
        def remap_line(line):
            if line.startswith("AppletOrder="):
                return "AppletOrder=" + ";".join(str(ids.get(int(x), x)) for x in line[12:].split(";") if x)
            if line.startswith("lastScreen=") and not line.startswith("lastScreen=-"):
                return f"lastScreen={screen}"
            if line.startswith("panelWidgets="):
                return re.sub(r'"id":(\d+)', lambda m: f'"id":{ids.get(int(m.group(1)), int(m.group(1)))}', line)
            return line
        for h, lines in groups:
            cfg.groups.append([remap_header(h), [remap_line(l) for l in lines]])
        cfg.changed = True
        on[screen] = nid
        if rc is not None and rc.find("PlasmaViews", f"Panel {main}"):
            for line in rc.find("PlasmaViews", f"Panel {main}")[1]:
                if "=" in line:
                    k, v = line.split("=", 1)
                    rc.set(["PlasmaViews", f"Panel {nid}"], k, v)
        log(f"menu bar copied to screen {screen + 1}")
    if rc is not None:
        rc.save()


def menu_bar_views(cfg, tree):
    """Bars added while the session ran (screens.js) can't set how Plasma draws them:
    give each the main bar's look (glass behind the items, no panel background)."""
    path = Path(tree) / "plasmashellrc"
    bars = menu_bars(cfg)
    if not path.exists() or len(bars) < 2:
        return
    rc = KConfig(path)
    on = {}
    for cid in bars:
        try:
            on.setdefault(int(cfg.get(["Containments", str(cid)], "lastScreen", "-1")), cid)
        except ValueError:
            pass
    main = rc.find("PlasmaViews", f"Panel {on.get(0, min(bars))}")
    if not main:
        return
    for cid in bars:
        for line in main[1]:
            if "=" in line:
                k, v = line.split("=", 1)
                rc.set(["PlasmaViews", f"Panel {cid}"], k, v)
    if rc.save():
        log("menu bars on every screen drawn alike")


def menu_bar(tree):
    path = Path(tree) / "plasma-org.kde.plasma.desktop-appletsrc"
    if not path.exists():
        return
    cfg = KConfig(path)
    for cid in menu_bars(cfg):
        fix_menu_bar(cfg, cid)
    menu_bar_every_screen(cfg, tree, screen_count())
    menu_bar_views(cfg, tree)
    if cfg.save():
        log("menu bar items set to Battery, Wi-Fi, Spotlight, Control Center, clock")


# --- our own widgets, and the notification widget without its bell ---------------------
def install_plasmoids():
    for src in sorted((HERE / "plasmoids").iterdir()):
        dst = PLASMOIDS / src.name
        same = dst.exists() and all(
            (dst / f.relative_to(src)).exists() and (dst / f.relative_to(src)).read_bytes() == f.read_bytes()
            for f in src.rglob("*") if f.is_file())
        if not same:
            shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst)
            log(f"installed {src.name}")


# --- desktop widgets, as on a Mac ----------------------------------------------------------
# The Tahoe Shell bundles a Mac widget pack (Calendar, Clocks, World Clocks, Weather, Music,
# Timer, Photos: jaxparrow07's Liquid Glass widgets) but installs it only from its setup
# wizard. kali-looks installs it with the Shell's own code, so it gets the same Tahoe
# adjustments, and adds a Reminders widget (looks/macos/widgets) built on the pack's glass
# and colors.
MAC_SRC = HOME / ".local/share/kali-looks/src/macos-tahoe"
WIDGET_PACK = MAC_SRC / "src/offline/desktop-widgets/liquidglass-kde-widgets.tar.zst"
PACK_PREFIX = "com.jaxparrow07.macoswidgets."
PACK_STAMP = HOME / ".local/share/kali-looks/tahoe-widgets.stamp"
REMINDERS = "org.kalilooks.widget.reminders"
# a pack widget whose glass parts the Reminders widget borrows
PACK_DONOR = PLASMOIDS / (PACK_PREFIX + "calendar") / "contents/ui"
DONOR_FILES = ("components", "config/ConfigAppearance.qml", "config/GlassAppearancePage.qml",
               "config/SliderField.qml")


def install_widget_pack():
    if not WIDGET_PACK.is_file():
        return
    stamp = f"{WIDGET_PACK.stat().st_size} {int(WIDGET_PACK.stat().st_mtime)}\n"
    have = PACK_STAMP.read_text() if PACK_STAMP.exists() else ""
    if have != stamp or not (PLASMOIDS / (PACK_PREFIX + "calendar")).is_dir():
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from steps import plasmoids; "
                "plasmoids.install_desktop_widgets(True, None)")
        r = subprocess.run([sys.executable, "-B", "-c", code, str(MAC_SRC / "src/scripts")],
                           env={**os.environ, "MTTKDE_NO_CONFIRM": "1", "MAC_TAHOE_NO_UPDATE_CHECK": "true"},
                           capture_output=True, text=True)
        if r.returncode != 0 or not (PLASMOIDS / (PACK_PREFIX + "calendar")).is_dir():
            log("couldn't install the desktop widget pack: " + (r.stderr.strip().splitlines() or ["?"])[-1])
            return
        PACK_STAMP.parent.mkdir(parents=True, exist_ok=True)
        PACK_STAMP.write_text(stamp)
        log("desktop widgets: Calendar, Clocks, World Clocks, Weather, Music, Timer, Photos")
    # A Mac's widgets are full color on a clear desktop and turn to glass when a window
    # opens (Widget style: Automatic). The pack's default is glass all the time.
    off = '<entry name="autoStyle" type="Bool">\n            <default>false</default>'
    for xml in PLASMOIDS.glob(PACK_PREFIX + "*/contents/config/main.xml"):
        text = xml.read_text(encoding="utf-8")
        if off in text:
            xml.write_text(text.replace(off, off.replace("false", "true")), encoding="utf-8")


WIDGET_STYLE = HERE / "widget-style/WidgetStyle.qml"


def widget_style_menu():
    """Widget Style (Automatic, Solid, Glass) in every pack widget's right-click menu,
    for all the desktop's widgets at once, as in a Mac's Desktop & Dock settings. Without
    it the choice sits two windows deep, per widget, in the Tahoe Settings app."""
    src = WIDGET_STYLE.read_bytes()
    for main in sorted(PLASMOIDS.glob(PACK_PREFIX + "*/contents/ui/main.qml")):
        comp = main.parent / "components/WidgetStyle.qml"
        if not comp.parent.is_dir():
            continue
        if not comp.is_file() or comp.read_bytes() != src:
            comp.write_bytes(src)
        text = main.read_text(encoding="utf-8")
        if "kaliWidgetStyle" in text:
            continue
        new = re.sub(r"(\n([ \t]*)WidgetActions \{ id: commonActions \}\n)",
                     r"\1\2WidgetStyle { id: kaliWidgetStyle }\n", text, count=1)
        new = re.sub(r"(Plasmoid\.contextualActions: \[[^\]\n]*?), settingsEntry\]",
                     r"\1].concat(kaliWidgetStyle.list, [settingsEntry])", new, count=1)
        if new.count("kaliWidgetStyle") == 2:
            main.write_text(new, encoding="utf-8")
        else:
            log(f"couldn't add Widget Style to {main.parents[2].name}'s menu")


MENU_SHOTS_SRC = HERE / "menu-shots/menu-shots.c"
MENU_SHOTS = HOME / ".local/share/kali-looks/menu-shots/menu-shots"


def menu_shots(tree):
    """⇧⌘3 / ⇧⌘4 / ⇧⌘5 take a screenshot while a menu is open, as on a Mac (an open
    menu holds the keyboard on X11, so KDE's shortcuts never see the keys). Built here
    from menu-shots.c; this look's autostart starts it, so it runs in the Tahoe session only."""
    src = MENU_SHOTS_SRC.read_bytes()
    built = MENU_SHOTS.with_name("menu-shots.c")
    if not MENU_SHOTS.is_file() or not built.is_file() or built.read_bytes() != src:
        MENU_SHOTS.parent.mkdir(parents=True, exist_ok=True)
        try:
            r = subprocess.run(["cc", "-O2", "-o", str(MENU_SHOTS), str(MENU_SHOTS_SRC), "-lX11", "-lXi"],
                               capture_output=True, text=True)
        except OSError:
            r = None
        if not r or r.returncode != 0:
            log("couldn't build menu-shots (needs gcc and libxi-dev): screenshots won't work over open menus")
            return
        built.write_bytes(src)
        log("screenshot shortcuts work over open menus (menu-shots)")
    entry = Path(tree) / "autostart/kali-looks-menu-shots.desktop"
    text = f"""[Desktop Entry]
Type=Application
Name=kali-looks menu screenshots
Comment=Screenshot shortcuts that also work while a menu is open
Exec={MENU_SHOTS}
NoDisplay=true
OnlyShowIn=KDE;
X-KDE-autostart-phase=2
"""
    if not entry.is_file() or entry.read_text() != text:
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text(text)


def install_widgets():
    """Our widgets, each with the pack's glass components copied in (rebuilt when the
    repo's or the pack's files change)."""
    for src in sorted((HERE / "widgets").iterdir()):
        if not (src / "metadata.json").is_file():
            continue
        dst = PLASMOIDS / src.name
        want = {f.relative_to(src): f for f in src.rglob("*") if f.is_file()}
        if PACK_DONOR.is_dir():
            for part in DONOR_FILES:
                base = PACK_DONOR / part
                for f in (base.rglob("*") if base.is_dir() else [base]):
                    if f.is_file():
                        want[Path("contents/ui") / f.relative_to(PACK_DONOR)] = f
        same = dst.is_dir() and all((dst / rel).is_file() and (dst / rel).read_bytes() == f.read_bytes()
                                    for rel, f in want.items())
        if same:
            continue
        shutil.rmtree(dst, ignore_errors=True)
        for rel, f in want.items():
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst / rel)
        log(f"installed {src.name}")


# Edit Widgets… opens a Mac-style gallery (looks/macos/gallery) instead of KDE's side panel:
# installed into this look's own copy of the Plasma shell, which views/Desktop.qml is
# pointed at, shown as a sheet at the bottom of the screen.
GALLERY_MARK = "/* kali-looks: gallery */"
GALLERY_EDITS = [
    ('Qt.resolvedUrl("../explorer/WidgetExplorer.qml")',
     'Qt.resolvedUrl("../explorer/MacWidgetGallery.qml") ' + GALLERY_MARK),
    ("    property QtObject widgetExplorer\n",
     "    property QtObject widgetExplorer\n"
     "    readonly property bool galleryOpen: sidePanelStack.state === \"widgetExplorer\" " + GALLERY_MARK + "\n"),
    # Plasma turns its edit mode on with the widget panel (and again as it closes); the
    # gallery leaves it off, so once it's closed, however that happened, it's off again
    ("    readonly property bool galleryOpen: sidePanelStack.state === \"widgetExplorer\" " + GALLERY_MARK + "\n",
     "    readonly property bool galleryOpen: sidePanelStack.state === \"widgetExplorer\" " + GALLERY_MARK + "\n"
     "    onGalleryOpenChanged: if (!galleryOpen) galleryEditEnd.restart() " + GALLERY_MARK + "\n"
     "    Timer { id: galleryEditEnd; interval: 300; onTriggered: if (root.containment) root.containment.plasmoid.corona.editMode = false } " + GALLERY_MARK + "\n"),
    ("scale: containment?.plasmoid.corona.editMode ? scaleFactor : 1",
     "scale: containment?.plasmoid.corona.editMode && !root.galleryOpen ? scaleFactor : 1 " + GALLERY_MARK),
    ("active: containment?.plasmoid.corona.editMode || editModeUiTimer.running",
     "active: (containment?.plasmoid.corona.editMode || editModeUiTimer.running) && !root.galleryOpen " + GALLERY_MARK),
    ("location: sideBarOnRightEdge ? PlasmaCore.Types.RightEdge : PlasmaCore.Types.LeftEdge",
     "location: root.galleryOpen ? PlasmaCore.Types.Floating : sideBarOnRightEdge ? PlasmaCore.Types.RightEdge : PlasmaCore.Types.LeftEdge " + GALLERY_MARK),
    ("        x: {\n            let result = desktop.x;",
     "        x: {\n            if (root.galleryOpen) { " + GALLERY_MARK + "\n"
     "                return desktop.x + Math.round((desktop.screenGeometry.width - sidePanel.width) / 2);\n"
     "            }\n            let result = desktop.x;"),
    ("y: desktop.y + (containment ? referenceRect.y : 0)",
     "y: root.galleryOpen ? desktop.y + desktop.screenGeometry.height - sidePanel.height - 100 " + GALLERY_MARK + "\n"
     "           : desktop.y + (containment ? referenceRect.y : 0)"),
    ("height: containment ? sidePanel.referenceRect.height - sidePanel.margins.top - sidePanel.margins.bottom : 1000",
     "height: root.galleryOpen && item ? item.implicitHeight " + GALLERY_MARK + "\n"
     "                : containment ? sidePanel.referenceRect.height - sidePanel.margins.top - sidePanel.margins.bottom : 1000"),
]


def widget_gallery(shell):
    """shell: the look's Plasma shell package (…/plasma/shells/org.kde.plasma.desktop)."""
    shell = Path(shell)
    desktop = shell / "contents/views/Desktop.qml"
    if not desktop.is_file():
        return
    src = HERE / "gallery"
    explorer = shell / "contents/explorer"
    changed = False
    for f in [src / "MacWidgetGallery.qml"] + sorted((src).rglob("*.js")) + sorted((src / "previews").glob("*.png")):
        rel = f.relative_to(src)
        dst = explorer / (rel if rel.name == "MacWidgetGallery.qml" else Path("gallery") / rel)
        if not dst.is_file() or dst.read_bytes() != f.read_bytes():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            changed = True
    # each edit once, in order (a later one can build on an earlier one); nothing is
    # written unless every edit that's still missing finds its place
    text = desktop.read_text()
    new_text = text
    for old, new in GALLERY_EDITS:
        if new in new_text:
            continue
        if new_text.count(old) != 1:
            log("widget gallery: Plasma's Desktop.qml changed upstream; KDE's widget panel stays")
            new_text = text
            break
        new_text = new_text.replace(old, new, 1)
    if new_text != text:
        desktop.write_text(new_text)
        changed = True
    if changed:
        log("Edit Widgets… opens the Mac widget gallery")


WIDGETS_PLACED = ".kali-looks-widgets-placed"
PLACE_WIDGETS = """(function () {
    const unit = Math.min(208, Math.max(160, Math.floor((screenGeometry(0).height - 188) / 3)));
    const gap = 16, left = 48, top = 28;
    const desk = Array.from(desktops()).find(d => d.screen === 0);
    if (!desk || knownWidgetTypes.indexOf("REMINDERS") < 0) { print("not ready"); return; }
    const have = desk.widgets().map(w => w.type);
    // like a Mac's desktop after you add a few: Reminders (medium) on top, Calendar and Clock under it
    const wanted = [
        ["REMINDERS", left, top, 2 * unit + gap, unit, {widgetSize: "medium"}],
        ["PREFIXcalendar", left, top + unit + gap, unit, unit, {}],
        ["PREFIXclock-analog", left + unit + gap, top + unit + gap, unit, unit, {}],
    ];
    let placed = 0;
    for (const [type, x, y, w, h, cfg] of wanted) {
        if (have.indexOf(type) >= 0 || knownWidgetTypes.indexOf(type) < 0) continue;
        const widget = desk.addWidget(type, x, y, w, h);
        if (!widget) continue;
        widget.currentConfigGroup = ["General"];
        for (const k in cfg) widget.writeConfig(k, cfg[k]);
        placed++;
    }
    print("placed: " + placed);
})();""".replace("REMINDERS", REMINDERS).replace("PREFIX", PACK_PREFIX)


def place_widgets():
    """Once per look: put Reminders, Calendar and a clock on the desktop (top left).
    Removed ones stay removed; Edit Widgets… (right-click the desktop) adds more."""
    tree = (HOME / ".config").resolve()
    mark = tree / WIDGETS_PLACED
    if mark.exists() or not (PLASMOIDS / REMINDERS).is_dir():
        return
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(PLACE_WIDGETS)
    out = plasma_script(f.name)
    os.unlink(f.name)
    if out.startswith("placed:"):
        mark.write_text("")
        log("desktop widgets " + out)


def no_bell():
    """The notification widget shows the banners, but a Mac has no bell icon in the menu
    bar: its button takes no space (banners and Control Center's list still work)."""
    qml = PLASMOIDS / (TAHOE + "notifications") / "contents/ui/main.qml"
    if not qml.exists():
        return
    s = qml.read_text()
    if f"{MARK}: no bell" in s:
        return
    anchor = "    fullRepresentation: Controls.PanelButton {\n"
    if anchor not in s:
        log("notifications: layout changed upstream, bell left as is")
        return
    s = s.replace(anchor, anchor + f"        // {MARK}: no bell in the menu bar, as on a Mac\n"
                  "        visible: false; implicitWidth: 0; Layout.minimumWidth: 0; Layout.maximumWidth: 0\n", 1)
    if "import QtQuick.Layouts" not in s:
        s = s.replace("import QtQuick\n", "import QtQuick\nimport QtQuick.Layouts\n", 1)
    qml.write_text(s)
    log("notifications: bell hidden")


# --- wallpaper: the theme names Tahoe's picture with the wrong file type ----------------
def wallpaper_defaults():
    """MacTahoe's Plasma theme says its default wallpaper is a .jpeg, but the picture is a
    .jpg, so Plasma fell back to its own blue "Next". New desktops (a screen plugged in)
    start from these defaults."""
    for theme in (HOME / ".local/share/plasma/desktoptheme").glob("MacTahoeLiquidKde-*/plasmarc"):
        s = theme.read_text()
        n = re.sub(r"(?m)^defaultFileSuffix=\.jpeg$", "defaultFileSuffix=.jpg", s)
        if n != s:
            theme.write_text(n)
            log(f"{theme.parent.name}: default wallpaper found again (.jpg)")
    for lnf in (HOME / ".local/share/plasma/look-and-feel").glob("org.kde.mac-tahoe-liquid-kde.*/contents/defaults"):
        s = lnf.read_text()
        if re.search(r"(?m)^\[Wallpaper\]$", s):
            continue
        lnf.write_text(s.rstrip("\n") + "\n\n[Wallpaper]\nImage=MacTahoe\n")
        log(f"{lnf.parent.parent.name}: new desktops start with the Tahoe wallpaper")


# --- app colors: the Tahoe widget style is Kvantum, and needs its theme here -----------
KVANTUM_SRC = HOME / ".local/share/kali-looks/src/macos-tahoe/src/offline/kvantum/mac-tahoe-liquid-kde"


def kvantum(tree):
    """The "MacTahoe" Qt style is the Kvantum engine with Tahoe's theme. The upstream
    installer copies that theme to the real ~/.config, which was another session's
    settings folder, so in this look Kvantum found no theme and drew every app with its
    built-in dark grey (and told the desktop portal "dark mode", so the rest followed)."""
    if not KVANTUM_SRC.is_dir():
        return
    kv = Path(tree) / "Kvantum"
    for name in ("mac-tahoe-liquid-kde", "mac-tahoe-liquid-kdeDark"):
        dst = kv / name
        for ext in (".kvconfig", ".svg"):
            src = KVANTUM_SRC / (name + ext)
            if not src.exists():
                continue
            target = dst / (name + ext)
            if not target.exists():
                dst.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, target)
                log(f"Kvantum: {name}{ext} in place")
        solid_content(dst / (name + ".kvconfig"))
    chooser = kv / "kvantum.kvconfig"
    text = chooser.read_text() if chooser.exists() else ""
    # (a skin's recolored copies of the same theme count too: Storybook, Adventure)
    if re.search(r"(?m)^theme=mac-tahoe-liquid-kde(Storybook|Adventure|Seasons|Quest)?(Dark)?$", text):
        return
    kdeglobals = Path(tree) / "kdeglobals"
    scheme = re.search(r"(?m)^ColorScheme=(.*)$", kdeglobals.read_text()) if kdeglobals.exists() else None
    theme = "mac-tahoe-liquid-kdeDark" if scheme and scheme.group(1).strip().endswith("Dark") else "mac-tahoe-liquid-kde"
    cfg = KConfig(chooser) if chooser.exists() else None
    if cfg is None:
        chooser.write_text(f"[General]\ntheme={theme}\n")
    else:
        cfg.set(["General"], "theme", theme)
        cfg.save()
    log(f"Kvantum: apps drawn with {theme}")


# --- the desktop's right-click menu and Spotlight --------------------------------------
def desktop_menu(tree):
    """A Mac's desktop menu has no "Enter Edit Mode" or "Display Configuration" (KDE's);
    New Folder, sorting and Change Wallpaper have their KDE counterparts there already.
    It does have Edit Widgets… (KDE's "Add or Manage Widgets…", renamed in locale/)."""
    path = Path(tree) / "plasma-org.kde.plasma.desktop-appletsrc"
    if not path.exists():
        return
    cfg = KConfig(path)
    for n in cfg.children("ActionPlugins"):
        if cfg.get(["ActionPlugins", str(n)], "RightButton;NoModifier") != "org.kde.contextmenu":
            continue
        for key in ("desktop edit mode", "edit mode", "_display_settings"):
            cfg.set(["ActionPlugins", str(n), "RightButton;NoModifier"], key, "false")
        cfg.set(["ActionPlugins", str(n), "RightButton;NoModifier"], "add widgets", "true")
    if cfg.save():
        log("desktop menu: Edit Widgets…, no Enter Edit Mode or Display Configuration")


def spotlight(tree):
    """Spotlight floats in the middle of the screen; KRunner sits on the top edge unless
    it's free-floating."""
    path = Path(tree) / "krunnerrc"
    if not path.exists():
        path.write_text("[General]\nFreeFloating=true\n")
        log("Spotlight (KRunner) floats mid-screen")
        return
    cfg = KConfig(path)
    cfg.set(["General"], "FreeFloating", "true")
    if cfg.save():
        log("Spotlight (KRunner) floats mid-screen")


# --- the Dock, as on a Mac with default settings -----------------------------------------
ICONTASKS = "org.kde.mac.tahoe.liquid.icontasks"
# Dock magnification (System Settings > Desktop & Dock > Magnification on a Mac), in %.
# The Dock's window leaves room for 18% before the top of a grown icon is cut off
# (patch-dock-magnify.py; Trash, Downloads and the recent apps join it, see DOCK_LABELS).
DOCK_MAGNIFICATION = 118


def dock(tree):
    """Magnification on (patch-dock-magnify.py), only app names on hover, and windows stop
    above the Dock, as Zoom fills the space between the Dock and the menu bar."""
    path = Path(tree) / "plasma-org.kde.plasma.desktop-appletsrc"
    if not path.exists():
        return
    cfg = KConfig(path)
    docks = []
    for cid in cfg.children("Containments"):
        c = ["Containments", str(cid)]
        if cfg.get(c, "plugin") != "org.kde.panel":
            continue
        for a in cfg.children(*c, "Applets"):
            if cfg.get(c + ["Applets", str(a)], "plugin") == ICONTASKS:
                cfg.set(c + ["Applets", str(a), "Configuration", "General"], "dockMagnification", str(DOCK_MAGNIFICATION))
                # pointing at an open app shows its name, not KDE's window preview
                cfg.set(c + ["Applets", str(a), "Configuration", "General"], "showToolTips", "false")
                # clicking an app with several windows opens App Expose (pick one), like a Mac
                cfg.set(c + ["Applets", str(a), "Configuration", "General"], "groupedTaskVisualization", "2")
                docks.append(cid)
    if cfg.save():
        log("Dock: magnification, names only on hover")
    rcpath = Path(tree) / "plasmashellrc"
    if docks and rcpath.exists():
        rc = KConfig(rcpath)
        for cid in docks:
            rc.set(["PlasmaViews", f"Panel {cid}"], "panelVisibility", "0")
        if rc.save():
            log("Dock: windows stop above it")


MINIMIZED = "org.kalilooks.tahoe.minimized"


def dock_minimized(tree):
    """Minimized windows in the Dock, as on a Mac (plasmoids/org.kalilooks.tahoe.minimized):
    the widget sits just before the Trash. Its pictures come from dock-shots (a user
    service, see screens_watcher)."""
    path = Path(tree) / "plasma-org.kde.plasma.desktop-appletsrc"
    if not path.exists():
        return
    cfg = KConfig(path)
    for cid in cfg.children("Containments"):
        c = ["Containments", str(cid)]
        if cfg.get(c, "plugin") != "org.kde.panel":
            continue
        applets = {a: cfg.get(c + ["Applets", str(a)], "plugin") for a in cfg.children(*c, "Applets")}
        if ICONTASKS not in applets.values():
            continue
        order = [int(a) for a in (cfg.get(c + ["General"], "AppletOrder") or "").split(";") if a.strip().isdigit()]
        order += [a for a in sorted(applets) if a not in order]
        mine = [a for a, q in applets.items() if q == MINIMIZED]
        if mine:
            new = mine[0]
        else:
            new = cfg.max_id() + 1
            cfg.set(c + ["Applets", str(new)], "immutability", "1")
            cfg.set(c + ["Applets", str(new)], "plugin", MINIMIZED)
        order = [a for a in order if a != new]
        trash = [a for a in order if applets.get(a) == TAHOE + "trashcan"]
        order.insert(order.index(trash[0]) if trash else len(order), new)
        cfg.set(c + ["General"], "AppletOrder", ";".join(map(str, order)))
    if cfg.save():
        log("Dock: minimized windows before the Trash")


DOCK_QML = {
    # plasmoid: [(old, new), ...]; the icon stays as it is under the pointer
    TAHOE + "trashcan": [("active: mouseArea.containsMouse || root.containsAcceptableDrag",
                          "active: root.containsAcceptableDrag /* kali-looks */"),
                         ("hovered: mouseArea.containsMouse", "hovered: false /* kali-looks */"),
                         # the label says "Trash", as on a Mac (no item count)
                         ("            subText: root.toolTipSubText", "            subText: \"\" /* kali-looks */")],
    TAHOE + "downloads": [("active: pointer.containsMouse || popup.visible", "active: false /* kali-looks */"),
                          ("hovered: pointer.containsMouse", "hovered: false /* kali-looks */")],
    TAHOE + "launcher": [("active: mouseArea.containsMouse", "active: false /* kali-looks */"),
                         ("hovered: mouseArea.containsMouse", "hovered: false /* kali-looks */")],
}


def dock_hover():
    """Apps, Downloads and Trash: no wash or growth under the pointer (Trash still
    darkens while you drag something over it, as on a Mac)."""
    for plasmoid, edits in DOCK_QML.items():
        for qml in sorted((PLASMOIDS / plasmoid / "contents/ui").glob("*.qml")):
            s = qml.read_text()
            n = s
            for old, new in edits:
                n = n.replace(old, new)
            if n != s:
                qml.write_text(n)
                log(f"Dock: {plasmoid.rsplit('.', 1)[-1]} icon steady under the pointer")


# A Mac shows a Dock item's name the moment the pointer reaches it. Plasma waits 0.7 s,
# and the Downloads stack had no name at all (its tooltip only exists for icons
# folded into a panel, and here it's shown full). (plasmoid, mark, old, new)
INSTANT = "if (containsMouse) showToolTip() // kali-looks: name at once"
DOCK_LABELS = [
    (TAHOE + "trashcan", "name at once",
     "            mainText: Plasmoid.title\n",
     "            mainText: Plasmoid.title\n            onContainsMouseChanged: " + INSTANT + "\n"),
    # Recent apps (after the Dock's divider)
    (TAHOE + "dockseparator", "name at once",
     "                mainText: modelData.name\n",
     "                mainText: modelData.name\n                onContainsMouseChanged: " + INSTANT + "\n"),
    (TAHOE + "downloads", "Downloads name",
     "        MouseArea {\n            id: pointer\n            anchors.fill: parent\n"
     "            hoverEnabled: true\n            onClicked: Plasmoid.activated()\n        }\n",
     "        // kali-looks: Downloads name above the stack, as on a Mac\n"
     "        PlasmaCore.ToolTipArea {\n            anchors.fill: parent\n"
     "            mainText: i18n(\"Downloads\")\n            active: !popup.visible\n"
     "            onContainsMouseChanged: " + INSTANT + "\n"
     "            MouseArea {\n                id: pointer\n                anchors.fill: parent\n"
     "                hoverEnabled: true\n                onClicked: Plasmoid.activated()\n            }\n        }\n"),
]



def _fisheye(icon, pad):
    """Lines for a Dock icon outside the task manager (recent apps, Downloads, Trash):
    it joins the task manager's magnification (patch-dock-magnify.py), growing and
    moving with the apps around it and reporting where the pointer is."""
    m = f"{icon}.dockManager"
    lines = [
        "// kali-looks: dock fisheye, with the apps (the task manager runs it for the Dock)",
        "readonly property var dockManager: NativeLauncher.DockMetrics.cells.find(c => c.taskManager"
        f" && c.panelWindow === {icon}.Window.window)?.applet ?? null",
        f"onDockManagerChanged: if (dockManager && dockManager.registerDockIcon) dockManager.registerDockIcon({icon})",
        f"Component.onDestruction: if (dockManager && dockManager.unregisterDockIcon) dockManager.unregisterDockIcon({icon})",
        "transform: [",
        "    Scale {",
        f"        origin.x: {icon}.width / 2",
        f"        origin.y: {icon}.iconItem.parent.y + {icon}.iconItem.y + {icon}.iconItem.height",
        "        xScale: yScale",
        f"        yScale: 1.0 + ({m}?.dockGrowthOf ? {m}.dockGrowthOf({icon}) : 0)",
        f"        Behavior on yScale {{ enabled: {m}?.dockPointerEdge ?? true; NumberAnimation {{ duration: 120; easing.type: Easing.OutCubic }} }}",
        "    },",
        "    Translate {",
        f"        x: {m}?.dockShiftOf ? {m}.dockShiftOf({icon}) : 0",
        f"        Behavior on x {{ enabled: {m}?.dockPointerEdge ?? true; NumberAnimation {{ duration: 120; easing.type: Easing.OutCubic }} }}",
        "    }",
        "]",
        "HoverHandler {",
        "    margin: 6",
        "    readonly property real sceneX: hovered ? point.scenePosition.x : -1",
        "    onSceneXChanged: {",
        f"        const m = {m};",
        "        if (!m || !m.setDockPointer) return;",
        "        if (sceneX >= 0) m.setDockPointer(sceneX); else m.leaveDockPointer();",
        "    }",
        "}",
    ]
    return "".join(pad + l + "\n" for l in lines)


DOCK_LABELS += [
    (TAHOE + "trashcan", "dock fisheye",
     "            id: trashIcon\n",
     "            id: trashIcon\n" + _fisheye("trashIcon", " " * 12)),
    # Trash's tooltip area lies over its icon, and newer Qt (6.11 on Ciel) stops hover at
    # that top MouseArea, so the icon's own HoverHandler never saw the pointer: the Trash
    # only grew as a neighbour. The tooltip area reports the pointer too.
    (TAHOE + "trashcan", "dock pointer from the tooltip area",
     "        PlasmaCore.ToolTipArea {\n            anchors.fill: parent\n",
     "        PlasmaCore.ToolTipArea {\n            anchors.fill: parent\n"
     "            // kali-looks: dock pointer from the tooltip area\n"
     "            HoverHandler {\n"
     "                margin: 6\n"
     "                readonly property real sceneX: hovered ? point.scenePosition.x : -1\n"
     "                onSceneXChanged: {\n"
     "                    const m = trashIcon.dockManager;\n"
     "                    if (!m || !m.setDockPointer) return;\n"
     "                    if (sceneX >= 0) m.setDockPointer(sceneX); else m.leaveDockPointer();\n"
     "                }\n"
     "            }\n"),
    (TAHOE + "downloads", "dock fisheye",
     "        id: downloadsIcon\n",
     "        id: downloadsIcon\n" + _fisheye("downloadsIcon", " " * 8)),
    (TAHOE + "dockseparator", "dock fisheye",
     "                NativeLauncher.DockIcon {\n                    anchors.centerIn: parent\n",
     "                NativeLauncher.DockIcon {\n                    id: recentIcon\n                    anchors.centerIn: parent\n"
     + _fisheye("recentIcon", " " * 20)),
]

def dock_labels():
    for plasmoid, mark, old, new in DOCK_LABELS:
        qml = PLASMOIDS / plasmoid / "contents/ui/main.qml"
        if not qml.exists():
            continue
        s = qml.read_text()
        if "kali-looks: " + mark in s:
            continue
        if old not in s:
            log(f"Dock: {plasmoid.rsplit('.', 1)[-1]} changed upstream; {mark} not added")
            continue
        qml.write_text(s.replace(old, new, 1))
        log(f"Dock: {plasmoid.rsplit('.', 1)[-1]}: {mark}")


def dock_dots():
    """The running-app dots are dark in light mode on a Mac; the theme draws them white."""
    import gzip
    svg = HOME / ".local/share/plasma/desktoptheme/MacTahoeLiquidKde-Light/widgets/tasks.svgz"
    if not svg.exists():
        return
    s = gzip.open(svg).read().decode()
    def recolor(m):
        return m.group(0).replace('fill="#ffffff"', 'fill="#1d1d1f"')
    n = re.sub(r'<rect\b[^>]*\bid="rect1153-3(?:-10|-0)?"[^>]*>', recolor, s)
    if n != s:
        with gzip.open(svg, "wb") as f:
            f.write(n.encode())
        for cache in (HOME / ".cache").glob("plasma_theme_MacTahoeLiquidKde-Light*.kcache"):
            cache.unlink(missing_ok=True)
        (HOME / ".cache/ksvg-elements").unlink(missing_ok=True)
        log("Dock: running dots dark, as in light mode on a Mac")


# --- recent apps in the Dock: a right-click menu and an off switch, as on a Mac -----------
RECENT_MARK = "kali-looks: recent apps menu"
RECENT_CONFIG = f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- {RECENT_MARK}: the switch macOS has in Desktop & Dock settings -->
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0"
      xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      xsi:schemaLocation="http://www.kde.org/standards/kcfg/1.0 http://www.kde.org/standards/kcfg/1.0/kcfg.xsd">
  <kcfgfile name=""/>
  <group name="General">
    <entry name="showRecentApps" type="Bool">
      <default>true</default>
    </entry>
  </group>
</kcfg>
"""
RECENT_EDITS = [
    ("import org.kde.kirigami as Kirigami\n",
     "import org.kde.kirigami as Kirigami\n"
     f"import org.kde.plasma.extras as PlasmaExtras // {RECENT_MARK}\n"),
    ("    Plasmoid.contextualActions: [settingsEntry]\n",
     """    // kali-looks: the recent apps switch; right-click the Dock's divider to turn them back on
    Plasmoid.contextualActions: [recentSwitch, settingsEntry]
    PlasmaCore.Action {
        id: recentSwitch
        text: i18n("Show Suggested and Recent Apps in Dock")
        checkable: true
        checked: root.showRecent
        onTriggered: root.setShowRecent(checked)
    }
    readonly property bool showRecent: Plasmoid.configuration.showRecentApps !== false
    onShowRecentChanged: Qt.callLater(updateRecentApps)
    function setShowRecent(on) {
        Plasmoid.configuration.showRecentApps = on;
        recentSwitch.checked = on;
    }
    function keepInDock(appId) {
        if (appId && root.manager?.addLauncher) root.manager.addLauncher("applications:" + appId);
    }
    function removeFromDock(row) {
        history.trigger(row, "forget", null); // KDE forgets it was used, so it leaves the Dock
    }
"""),
    ("        const result = [];\n",
     "        const result = [];\n"
     "        if (!showRecent) { recentApps = result; return; } // kali-looks: recent apps switch\n"),
    ("            result.push({row, name: ", "            result.push({row, id, name: "),
    ("                function activate() { history.trigger(modelData.row, \"\", null); }\n",
     """                function activate() { history.trigger(modelData.row, "", null); }
                // kali-looks: right-click menu, as for a recent app on a Mac
                function showMenu() { hideImmediately(); recentMenu.openRelative(); }
                Keys.onMenuPressed: showMenu()
                PlasmaExtras.Menu {
                    id: recentMenu
                    visualParent: recent
                    placement: Plasmoid.location === PlasmaCore.Types.LeftEdge ? PlasmaExtras.Menu.RightPosedTopAlignedPopup
                        : Plasmoid.location === PlasmaCore.Types.RightEdge ? PlasmaExtras.Menu.LeftPosedTopAlignedPopup
                        : Plasmoid.location === PlasmaCore.Types.TopEdge ? PlasmaExtras.Menu.BottomPosedLeftAlignedPopup
                        : PlasmaExtras.Menu.TopPosedLeftAlignedPopup
                    PlasmaExtras.MenuItem { text: i18n("Open"); onClicked: recent.activate() }
                    PlasmaExtras.MenuItem { separator: true }
                    PlasmaExtras.MenuItem {
                        text: i18n("Keep in Dock")
                        visible: !!root.manager?.addLauncher
                        onClicked: root.keepInDock(recent.modelData.id)
                    }
                    PlasmaExtras.MenuItem { text: i18n("Remove from Dock"); onClicked: root.removeFromDock(recent.modelData.row) }
                    PlasmaExtras.MenuItem { separator: true }
                    PlasmaExtras.MenuItem {
                        text: i18n("Show Suggested and Recent Apps in Dock")
                        checkable: true
                        checked: true
                        onClicked: root.setShowRecent(false)
                    }
                }
"""),
    ("                    TapHandler { onTapped: recent.activate() }\n",
     """                    TapHandler { onTapped: recent.activate() }
                    MouseArea { // kali-looks: right-click opens the recent app menu
                        anchors.fill: parent
                        acceptedButtons: Qt.RightButton
                        onPressed: recent.showMenu()
                    }
"""),
]


def recent_menu():
    """Right-click a recent app in the Dock: Open, Keep in Dock, Remove from Dock, and
    Show Suggested and Recent Apps in Dock (the switch for the whole section). With it
    off, right-click the Dock's divider to turn it back on."""
    base = PLASMOIDS / (TAHOE + "dockseparator") / "contents"
    qml = base / "ui/main.qml"
    if not qml.exists():
        return
    xml = base / "config/main.xml"
    if not xml.exists() or (RECENT_MARK in xml.read_text() and xml.read_text() != RECENT_CONFIG):
        xml.parent.mkdir(parents=True, exist_ok=True)
        xml.write_text(RECENT_CONFIG)
    s = qml.read_text()
    if RECENT_MARK in s:
        return
    # all or nothing: half a menu would break the Dock
    if any(s.count(old) != 1 for old, _ in RECENT_EDITS):
        log("Dock: dockseparator changed upstream; recent apps menu not added")
        return
    for old, new in RECENT_EDITS:
        s = s.replace(old, new, 1)
    qml.write_text(s)
    log("Dock: recent apps menu (Keep in Dock, Remove from Dock, the recent apps switch)")


SOLID_KEYS = ("base.color", "inactive.base.color", "alt.base.color", "inactive.alt.base.color")


def solid_content(kvconfig):
    """macOS keeps content areas (file lists, text, tables) solid and puts the glass in
    sidebars and toolbars; the theme made them 55% see-through."""
    if not kvconfig.exists():
        return
    s = kvconfig.read_text()
    n = s
    for key in SOLID_KEYS:
        n = re.sub(rf"(?m)^({re.escape(key)}=#[0-9A-Fa-f]{{6}})[0-9A-Fa-f]{{2}}$", r"\1", n)
    if n != s:
        kvconfig.write_text(n)
        log(f"Kvantum: solid content areas in {kvconfig.stem}")


# --- glass: run the Tahoe Shell's own generator on this look's settings ---------------
GLASS_SCRIPT = HOME / ".local/share/kali-looks/src/macos-tahoe/src/scripts/glass_surface_settings.py"


def glass(tree):
    """The generator makes the Finder profile for Dolphin and the windows' glass (and
    the Dock's) from the materials in kwinrc. It ran before this look had its own
    Kvantum folder, so Finder and the windows never got theirs."""
    kwinrc = Path(tree) / "kwinrc"
    if not GLASS_SCRIPT.exists() or not kwinrc.exists():
        return
    cfg = KConfig(kwinrc)
    raw = cfg.get(["Effect-liquidglass"], "ComponentMaterials", "")
    try:
        materials = json.loads(raw) if raw else None
    except ValueError:
        materials = None
    if not materials or "dock" not in materials:
        return
    finder = Path(tree) / "Kvantum/mac-tahoe-liquid-kdeFinder"
    if finder.is_dir():
        return
    env = dict(os.environ, XDG_CONFIG_HOME=str(tree))
    r = subprocess.run([sys.executable, str(GLASS_SCRIPT), "--apply"], input=json.dumps(materials),
                       capture_output=True, text=True, env=env, timeout=120)
    if r.returncode == 0:
        log("glass: Dock, windows and Finder profile generated")
    else:
        log("glass: generator failed: " + (r.stderr or r.stdout).strip()[:300])


# --- Finder: the file manager's name and sidebar, in this look only --------------------
LANG_VARIANT = "en_KL"   # an English "variant" holding only Finder's names
ENV_SCRIPT = """# kali-looks: Finder's names in the macOS Tahoe look. The en_KL English variant
# (~/.local/share/locale/en_KL) only renames Dolphin to Finder and its sidebar sections;
# everything else stays standard English. This look only; cleared when you switch.
case "${LANG:-en}" in
  en*|C|C.*|POSIX) case ":${LANGUAGE:-}:" in *:en_KL:*) ;; *) export LANGUAGE="en_KL:${LANGUAGE:-en_US}" ;; esac ;;
esac
"""


def finder_names(tree):
    """Dolphin is Finder here: in the menu bar, the Dock label, its windows' titles
    ("Downloads — Finder") and its sidebar (Favorites, Shared, Recents, Locations)."""
    msgs = HOME / ".local/share/locale" / LANG_VARIANT / "LC_MESSAGES"
    for po in sorted((HERE / "locale").glob("*.po")):
        mo = msgs / (po.stem + ".mo")
        if not mo.exists() or mo.stat().st_mtime < po.stat().st_mtime:
            msgs.mkdir(parents=True, exist_ok=True)
            if subprocess.run(["msgfmt", "-o", str(mo), str(po)]).returncode == 0:
                log(f"Finder: {po.stem} names in place")
    env = Path(tree) / "plasma-workspace/env/kali-looks-finder.sh"
    if not env.exists() or env.read_text() != ENV_SCRIPT:
        env.parent.mkdir(parents=True, exist_ok=True)
        env.write_text(ENV_SCRIPT)
        log("Finder: names on for this look")
    # the launcher entry (menu bar and Dock show its name); kali-looks keeps it in place
    # only while this look runs, like XP's and Windows 7's own names for it
    system = Path("/usr/share/applications/org.kde.dolphin.desktop")
    own = HOME / ".local/share/applications/org.kde.dolphin.desktop"
    if system.exists():
        lines = []
        for line in system.read_text().splitlines():
            if re.match(r"Name\[[^\]]+\]=", line):
                continue
            lines.append("Name=Finder" if line.startswith("Name=") else line)
        text = "# kali-looks: Finder in the macOS Tahoe look (made from Dolphin's own entry)\n" + "\n".join(lines) + "\n"
        if not own.exists() or own.read_text() != text:
            own.parent.mkdir(parents=True, exist_ok=True)
            own.write_text(text)
            log("Finder: menu bar and Dock name")


# --- Windows 7's window effects stay out of this look ----------------------------------
# AeroThemePlasma installs these system-wide and several are on by default, so they ran
# here too (Aero login, minimize "squash", popups, thumbnails...).
WINDOWS_EFFECTS = ("aeroglassblur", "aeroglide", "smodsnap", "smodglow", "smodpeekeffect",
                   "aeroshell-thumbnails", "dimscreenaero", "fadingpopupsaero", "loginaero", "squashaero")


def no_windows_effects(tree):
    path = Path(tree) / "kwinrc"
    if not path.exists():
        return
    cfg = KConfig(path)
    for effect in WINDOWS_EFFECTS:
        cfg.set(["Plugins"], effect + "Enabled", "false")
    if cfg.save():
        log("KWin: Windows 7's effects off in this look")


def plasma_script(path):
    """Runs a Plasma desktop script; again while Plasma is still starting (no answer
    yet, or the script says "not ready")."""
    import time
    q = shutil.which("qdbus6") or shutil.which("qdbus")
    if not q:
        return ""
    out = ""
    for _ in range(60):
        r = subprocess.run([q, "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript",
                            Path(path).read_text()], capture_output=True, text=True)
        out = r.stdout.strip()
        if r.returncode == 0 and "not ready" not in out:
            return out
        time.sleep(1)
    return out


def plasma_age():
    """Seconds since Plasma started (None while it isn't running)."""
    out = subprocess.run(["ps", "-o", "etimes=", "-C", "plasmashell"], capture_output=True, text=True).stdout.split()
    return min(int(a) for a in out) if out else None


def wait_for_plasma(settle=15, limit=60):
    """Until Plasma has run <settle> s: it puts its panels on their screens in its first
    seconds, and judging before that a screen can look bare."""
    import time
    for _ in range(limit):
        age = plasma_age()
        if age is not None and age >= settle:
            return True
        time.sleep(max(1, settle - age) if age is not None else 1)
    return False


def monitors():
    """[(name, x, y, w, h, primary)] from xrandr."""
    out = subprocess.run(["xrandr", "--listmonitors"], capture_output=True, text=True).stdout
    mons = []
    for m in re.finditer(r"^\s*\d+: \+(\*?)(\S+) (\d+)/\d+x(\d+)/\d+\+(-?\d+)\+(-?\d+)", out, re.M):
        star, name, w, h, x, y = m.groups()
        mons.append((name, int(x), int(y), int(w), int(h), star == "*"))
    return mons


def plasma_views_wrong():
    """What's out of place in how Plasma shows itself, [] when all is well. Each screen
    should have its desktop exactly on it and a menu bar along its top, and the Dock
    should be on the main screen. Judged from the windows Plasma has on the screen, not
    from its settings: after monitors come and go quickly, Plasma's settings can be
    right while it still draws a desktop half off its screen or a menu bar nowhere."""
    try:
        from Xlib import Xatom, display
    except ImportError:
        return []
    mons = monitors()
    pids = {int(x) for x in subprocess.run(["pgrep", "-x", "plasmashell"], capture_output=True,
                                            text=True).stdout.split()}
    if not mons or not pids:
        return []
    try:
        d = display.Display()
        root = d.screen().root
        a = d.intern_atom
        dock_t, desk_t = a("_NET_WM_WINDOW_TYPE_DOCK"), a("_NET_WM_WINDOW_TYPE_DESKTOP")
        clients = root.get_full_property(a("_NET_CLIENT_LIST"), Xatom.WINDOW)
        desks, docks = [], []
        for wid in (clients.value if clients else []):
            w = d.create_resource_object("window", wid)
            pid = w.get_full_property(a("_NET_WM_PID"), Xatom.CARDINAL)
            if not pid or pid.value[0] not in pids:
                continue
            t = w.get_full_property(a("_NET_WM_WINDOW_TYPE"), Xatom.ATOM)
            t = set(t.value) if t else set()
            g, at = w.get_geometry(), w.translate_coords(root, 0, 0)
            rect = (-at.x, -at.y, g.width, g.height)
            if desk_t in t:
                desks.append(rect)
            elif dock_t in t:
                docks.append(rect)
        d.close()
    except Exception:
        return []
    wrong = []
    bars = set()

    def near(a, b):  # a scale like 110% rounds sizes by a pixel or two
        return abs(a - b) <= 2
    for name, x, y, w, h, _ in mons:
        if not any(all(map(near, r, (x, y, w, h))) for r in desks):
            wrong.append(f"{name}: desktop out of place")
        bar = [r for r in docks if near(r[0], x) and near(r[1], y) and near(r[2], w)]
        bars.update(bar)
        if not bar:
            wrong.append(f"{name}: no menu bar")
    main = next((m for m in mons if m[5]), None)
    others = [r for r in docks if r not in bars]
    if main and others:
        _, x, y, w, h, _ = main
        if not any(x - 2 <= r[0] and r[0] + r[2] <= x + w + 2 and y - 2 <= r[1]
                   and r[1] + r[3] <= y + h + 2 for r in others):
            wrong.append("Dock not on the main screen")
    return wrong


def session_display():
    """DISPLAY and XAUTHORITY from KWin's own environment into systemd's: a restart once
    couldn't start Plasma again after Remote Desktop had taken DISPLAY out of the session
    (black screen)."""
    env = process_env("kwin_x11")
    pairs = [f"{k}={env[k]}" for k in ("DISPLAY", "XAUTHORITY") if env.get(k)]
    if pairs:
        subprocess.run(["systemctl", "--user", "set-environment", *pairs], check=False)


def process_env(name):
    """The environment your running <name> was started with ({} when it isn't running)."""
    pids = subprocess.run(["pgrep", "-x", "-u", str(os.getuid()), name], capture_output=True, text=True).stdout.split()
    try:
        raw = Path(f"/proc/{pids[0]}/environ").read_text(errors="replace")
    except (IndexError, OSError):
        return {}
    return dict(kv.split("=", 1) for kv in raw.split("\0") if "=" in kv)


def keep_apps_open():
    """Apps opened by something in the menu bar (System Settings from Control Center, say)
    run inside Plasma's own service, and systemd closes them with it when Plasma restarts.
    Move every one that has a window into a unit of its own first."""
    try:
        from Xlib import Xatom, display
        procs = Path("/sys/fs/cgroup" + subprocess.run(
            ["systemctl", "--user", "show", "-p", "ControlGroup", "--value", "plasma-plasmashell.service"],
            capture_output=True, text=True).stdout.strip()) / "cgroup.procs"
        inside = {int(x) for x in procs.read_text().split()}
        names, parent = {}, {}
        for pid in inside:
            try:
                stat = Path(f"/proc/{pid}/stat").read_text()
            except OSError:
                continue
            names[pid] = stat[stat.index("(") + 1:stat.rindex(")")]
            parent[pid] = int(stat[stat.rindex(")") + 2:].split()[1])
        d = display.Display(process_env("kwin_x11").get("DISPLAY"))
        root = d.screen().root
        clients = root.get_full_property(d.intern_atom("_NET_CLIENT_LIST"), Xatom.WINDOW)
        apps = set()
        for wid in (clients.value if clients else []):
            try:
                pid = d.create_resource_object("window", wid).get_full_property(
                    d.intern_atom("_NET_WM_PID"), Xatom.CARDINAL)
            except Exception:
                continue  # closed meanwhile
            if pid and pid.value[0] in names and names[pid.value[0]] != "plasmashell":
                apps.add(pid.value[0])
        d.close()
        # with everything they started themselves
        more = True
        while more:
            more = {pid for pid in names if parent[pid] in apps} - apps
            apps |= more
        if apps:
            unit = f"app-kali-looks-kept-{min(apps)}.scope"
            subprocess.run(["busctl", "--user", "call", "org.freedesktop.systemd1", "/org/freedesktop/systemd1",
                            "org.freedesktop.systemd1.Manager", "StartTransientUnit", "ssa(sv)a(sa(sv))",
                            unit, "fail", "2", "PIDs", "au", str(len(apps)), *map(str, sorted(apps)),
                            "Slice", "s", "app.slice", "0"],
                           check=True, stdout=subprocess.DEVNULL)
            log("kept open while Plasma restarts: " + ", ".join(sorted({names[a] for a in apps})))
    except Exception as e:
        log(f"couldn't check for apps inside Plasma ({e})")


RESTARTS = HOME / ".local/share/kali-looks/tahoe-plasma-restarts"


def restart_plasma():
    """Plasma started again, through its own service. Never more than twice in 10 minutes
    (a screen that keeps flickering must not keep the desktop restarting)."""
    import time
    now = time.time()
    try:
        recent = [float(t) for t in RESTARTS.read_text().split() if now - float(t) < 600]
    except (OSError, ValueError):
        recent = []
    if len(recent) >= 2:
        log("Plasma already restarted twice in 10 minutes: left as it is")
        return False
    RESTARTS.parent.mkdir(parents=True, exist_ok=True)
    RESTARTS.write_text(" ".join(map(str, recent + [now])))
    session_display()
    keep_apps_open()
    subprocess.run(["systemctl", "--user", "restart", "plasma-plasmashell.service"], check=False)
    for _ in range(20):
        time.sleep(1)
        if plasma_age() is not None:
            return True
    subprocess.run(["systemctl", "--user", "start", "plasma-plasmashell.service"], check=False)
    return plasma_age() is not None


# --- Scale (System Settings > Display) without logging out --------------------------------
# On X11 a program reads the scale once, when it starts, and Plasma only hands it out at
# login. So when it changes, do what the login does and start the desktop's own parts
# again. Apps already open keep their size until they're opened again.
def scale_factors(text):
    """{screen: scale} from "eDP=1.25;HDMI-A-0=1.25;", without the screens at 100%."""
    out = {}
    for part in (text or "").split(";"):
        name, _, value = part.rpartition("=")
        try:
            if name and abs(float(value) - 1) > 0.001:
                out[name] = float(value)
        except ValueError:
            pass
    return out


def scale_saved():
    path = HOME / ".config/kdeglobals"
    try:
        return KConfig(path).get(["KScreen"], "ScreenScaleFactors", "") or ""
    except OSError:
        return ""


def scale_live():
    import time
    if os.environ.get("XDG_SESSION_TYPE") == "wayland":
        return
    for _ in range(5):  # again if it was changed once more meanwhile
        running = process_env("plasmashell")
        if not running:
            return
        if scale_factors(scale_saved()) == scale_factors(running.get("QT_SCREEN_SCALE_FACTORS")):
            return
        # settings writes several files: wait until they've been still for a second
        want = None
        while want != scale_saved():
            want = scale_saved()
            time.sleep(1)
        if scale_factors(want) == scale_factors(running.get("QT_SCREEN_SCALE_FACTORS")):
            return
        percent = round(max(scale_factors(want).values(), default=1) * 100)
        log(f"display scale is now {percent}%: starting the desktop's own parts again")
        session_display()
        screen = {k: v for k, v in running.items() if k in ("DISPLAY", "XAUTHORITY")}
        env = {**os.environ, **screen, "QT_SCREEN_SCALE_FACTORS": want}
        # text size for apps that don't use Qt, as Plasma sets it at login
        try:
            dpi = int(KConfig(HOME / ".config/kcmfonts").get(["General"], "forceFontDPI", "0") or 0)
        except (OSError, ValueError):
            dpi = 0
        db = subprocess.run(["xrdb", "-query"], capture_output=True, text=True, env=env).stdout
        kept = "".join(line + "\n" for line in db.splitlines() if not line.startswith("Xft.dpi:"))
        new = kept + (f"Xft.dpi:\t{dpi}\n" if dpi > 0 else "")
        if new != db and kept:
            subprocess.run(["xrdb", "-load"], input=new, text=True, env=env, check=False)
        # what's started from now on gets the new scale
        subprocess.run(["dbus-update-activation-environment", "--systemd", "QT_SCREEN_SCALE_FACTORS"],
                       env=env, check=False)
        keep_apps_open()
        for verb, unit in (("restart", "plasma-kwin_x11.service"), ("restart", "plasma-plasmashell.service"),
                           ("try-restart", "plasma-krunner.service")):
            subprocess.run(["systemctl", "--user", verb, unit], check=False)
        for _ in range(20):
            time.sleep(1)
            if plasma_age() is not None:
                break
        else:
            subprocess.run(["systemctl", "--user", "start", "plasma-plasmashell.service"], check=False)
        time.sleep(4)
        subprocess.run(["notify-send", "-a", "Displays", "-i", "preferences-desktop-display",
                        f"Display scale is now {percent}%",
                        "Apps that are already open change size when you quit and open them again."],
                       env=env, check=False)


def screens_live():
    """The menu bar on every screen (screens.js), at login, whenever screens are plugged
    in or rearranged, and whenever Plasma starts. Then a check of what's really on the
    screens: when Plasma still draws itself out of place, it's restarted (the one thing
    that puts it back) and checked again."""
    import fcntl
    import time
    # one check at a time (a screen change and Plasma starting come together)
    RESTARTS.parent.mkdir(parents=True, exist_ok=True)
    lock = open(RESTARTS.parent / ".tahoe-screens.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    wait_for_plasma()
    # A monitor waking up (or a cable) comes and goes several times in a few seconds,
    # and Plasma moves its panels at each step. Judged once, mid-change, the Dock was
    # left on the wrong screen and a screen without a menu bar. So check again until the
    # screens have stayed the same and nothing needed fixing (up to about a minute).
    def screens_now():
        return subprocess.run(["xrandr", "--listmonitors"], capture_output=True, text=True).stdout

    def fix_panels():
        bars_added = False
        before = screens_now()
        for _ in range(15):
            out = plasma_script(HERE / "screens.js") or ""
            m = re.search(r"added: *(\S*)", out)
            r = re.search(r"removed: *(\d+)", out)
            bars = bool(m and m.group(1)) or bool(r and int(r.group(1)))
            fixed = bars or "Dock moved" in out
            bars_added = bars_added or bars
            if fixed:
                log(out)
            time.sleep(4)
            after = screens_now()
            if not fixed and after == before and "not ready" not in out:
                break
            before = after
        if bars_added:
            # How Plasma draws a bar (glass behind each item) is read when it starts:
            # new bars get the main bar's look from the next start.
            tree = (HOME / ".config").resolve()
            menu_bar_views(KConfig(tree / "plasma-org.kde.plasma.desktop-appletsrc"), tree)

    fix_panels()
    for _ in range(2):
        # out of place twice, 3 s apart (not a screen caught mid-change)
        wrong = plasma_views_wrong()
        if wrong:
            time.sleep(3)
            wrong = plasma_views_wrong()
        if not wrong:
            return
        log("Plasma is out of place (" + "; ".join(wrong) + "): restarting it")
        if not restart_plasma():
            return
        wait_for_plasma()
        fix_panels()
    wrong = plasma_views_wrong()
    if wrong:
        log("still out of place: " + "; ".join(wrong))


WALLPAPER_STATE = HOME / ".local/share/kali-looks/tahoe-wallpaper.json"
WALLPAPER_READ = """(function () {
  var out = [];
  desktops().forEach(function (d) {
    if (d.screen < 0) return;
    d.currentConfigGroup = ["Wallpaper", d.wallpaperPlugin, "General"];
    var keys = d.configKeys.slice().sort(), cfg = {};
    for (var k = 0; k < keys.length; k++) cfg[keys[k]] = String(d.readConfig(keys[k]));
    out.push({id: d.id, screen: d.screen, plugin: d.wallpaperPlugin, cfg: cfg});
  });
  print(JSON.stringify(out));
})();"""


def wallpaper_sync():
    """A wallpaper picked on one screen goes on every screen. Runs whenever Plasma
    saves its desktop settings: the screen whose wallpaper differs from the one last
    shared is the one you just changed, and the others take it."""
    q = shutil.which("qdbus6") or shutil.which("qdbus")
    if not q:
        return
    def plasma(script):
        r = subprocess.run([q, "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", script],
                           capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    out = plasma(WALLPAPER_READ)
    try:
        desks = json.loads(out) if out else []
    except ValueError:
        return
    if not desks:
        return
    key = lambda d: json.dumps({"plugin": d["plugin"], "cfg": d["cfg"]}, sort_keys=True)
    try:
        last = WALLPAPER_STATE.read_text()
    except OSError:
        last = None
    values = {key(d) for d in desks}
    if len(values) == 1:
        new = values.pop()
    else:
        changed = [d for d in desks if key(d) != last]
        # nothing shared yet: the main screen's wins
        if last is None or not changed:
            changed = sorted(desks, key=lambda d: d["screen"])
        picked = {key(d) for d in changed}
        if len(picked) != 1 and last is not None:
            changed = sorted(changed, key=lambda d: d["screen"])
        new = key(changed[0])
        want = json.loads(new)
        script = "(function () { var n = 0; var want = " + json.dumps(want) + ";" + """
  desktops().forEach(function (d) {
    if (d.screen < 0) return;
    if (d.wallpaperPlugin != want.plugin) d.wallpaperPlugin = want.plugin;
    d.currentConfigGroup = ["Wallpaper", want.plugin, "General"];
    var same = true;
    for (var k in want.cfg) if (String(d.readConfig(k)) != want.cfg[k]) same = false;
    if (same) return;
    for (var k in want.cfg) d.writeConfig(k, want.cfg[k]);
    d.reloadConfig(); n++;
  });
  print(n);
})();"""
        n = plasma(script)
        log(f"wallpaper shared to {n} more screen(s): {want['cfg'].get('Image', want['plugin'])}")
    if new != last:
        WALLPAPER_STATE.parent.mkdir(parents=True, exist_ok=True)
        WALLPAPER_STATE.write_text(new)


def screens_watcher(tree):
    """Runs screens_live whenever KDE saves a screen layout (a screen plugged in,
    unplugged or moved). The unit lives in this look's own config, so it only runs
    in the Tahoe session."""
    unit_dir = Path(tree) / "systemd/user"
    wants = unit_dir / "default.target.wants"
    wants.mkdir(parents=True, exist_ok=True)
    units = {
        "kali-looks-tahoe-screens.path": """[Unit]
Description=kali-looks: the Tahoe menu bar on every screen, when screens change

[Path]
PathChanged=%h/.local/share/kscreen
Unit=kali-looks-tahoe-screens.service

[Install]
WantedBy=default.target
""",
        "kali-looks-tahoe-screens.service": f"""[Unit]
Description=kali-looks: the Tahoe menu bar on every screen

[Service]
Type=oneshot
ExecStartPre=/bin/sleep 3
ExecStart=/usr/bin/python3 {HERE / 'tahoe-finish.py'} --screens
""",
        # each time Plasma starts (it can start with the Dock on the wrong screen)
        "kali-looks-tahoe-plasma-start.service": f"""[Unit]
Description=kali-looks: the Tahoe menu bars and Dock in place whenever Plasma starts
After=plasma-plasmashell.service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 {HERE / 'tahoe-finish.py'} --screens

[Install]
WantedBy=plasma-plasmashell.service
""",
        "kali-looks-tahoe-dock-shots.service": f"""[Unit]
Description=kali-looks: recent pictures of windows, for minimized windows in the Dock

[Service]
ExecStart=/usr/bin/python3 {HERE / 'dock-shots'}
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
""",
        "kali-looks-tahoe-wallpaper.path": """[Unit]
Description=kali-looks: a wallpaper picked on one screen goes on every screen

[Path]
PathChanged=%h/.config/plasma-org.kde.plasma.desktop-appletsrc
Unit=kali-looks-tahoe-wallpaper.service

[Install]
WantedBy=default.target
""",
        "kali-looks-tahoe-wallpaper.service": f"""[Unit]
Description=kali-looks: the same wallpaper on every screen

[Service]
Type=oneshot
ExecStartPre=/bin/sleep 1
ExecStart=/usr/bin/python3 {HERE / 'tahoe-finish.py'} --wallpaper
""",
        "kali-looks-tahoe-scale.path": """[Unit]
Description=kali-looks: a new display scale applies without logging out

[Path]
PathChanged=%h/.config/kdeglobals
Unit=kali-looks-tahoe-scale.service

[Install]
WantedBy=default.target
""",
        # kdeglobals changes a lot (colors, fonts): no start limit, or systemd gives up on it
        "kali-looks-tahoe-scale.service": f"""[Unit]
Description=kali-looks: the new display scale
StartLimitIntervalSec=0

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 {HERE / 'tahoe-finish.py'} --scale
""",
    }
    for name, text in units.items():
        f = unit_dir / name
        if not f.exists() or f.read_text() != text:
            f.write_text(text)
            log(f"wrote {name}")
    for unit in ("kali-looks-tahoe-screens.path", "kali-looks-tahoe-wallpaper.path",
                 "kali-looks-tahoe-scale.path", "kali-looks-tahoe-dock-shots.service"):
        link = wants / unit
        if not link.exists():
            link.symlink_to("../" + unit)
    shell_wants = unit_dir / "plasma-plasmashell.service.wants"
    shell_wants.mkdir(exist_ok=True)
    link = shell_wants / "kali-looks-tahoe-plasma-start.service"
    if not link.exists():
        link.symlink_to("../kali-looks-tahoe-plasma-start.service")


def wallpaper_repaint():
    """After screens change, every screen draws its wallpaper again. When Plasma rebuilds
    a screen's desktop (screen order changed, a screen plugged back in), the new one can
    keep showing the Tahoe default although its settings name your picture; setting the
    picture again makes it draw."""
    q = shutil.which("qdbus6") or shutil.which("qdbus")
    if not q:
        return
    script = """(function () { var n = 0;
  desktops().forEach(function (d) {
    if (d.screen < 0 || d.wallpaperPlugin != "org.kde.image") return;
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    var img = d.readConfig("Image");
    if (!img) return;
    d.writeConfig("Image", ""); d.reloadConfig();
    d.writeConfig("Image", img); d.reloadConfig(); n++;
  });
  print(n);
})();"""
    r = subprocess.run([q, "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", script],
                       capture_output=True, text=True)
    if r.returncode == 0:
        log(f"wallpaper drawn again on {r.stdout.strip()} screen(s)")


def keep_compositing(tree):
    """Games (Roblox's Sober, Steam games) ask KWin to turn compositing off while they
    run, which drops the Dock's and menus' glass to solid black for the whole desktop.
    A Mac never does that: the glass stays."""
    path = Path(tree) / "kwinrc"
    if not path.exists():
        return
    cfg = KConfig(path)
    cfg.set(["Compositing"], "WindowsBlockCompositing", "false")
    if cfg.save():
        log("glass stays on while games run")


def settings_forward():
    """Control Center settings links bring System Settings forward even when it's already
    open and minimized (settings-open, patch-controlcenter-forward.py). Also here, so a
    Tahoe set up before this gets it at the next login."""
    helper = HOME / ".local/bin/kali-looks-settings"
    src = HERE / "settings-open"
    if not helper.exists() or helper.read_bytes() != src.read_bytes():
        helper.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, helper)
        helper.chmod(0o755)
        log("installed kali-looks-settings")
    cc = PLASMOIDS / (TAHOE + "controlcenter")
    if cc.is_dir():
        for patch in ("patch-controlcenter-forward.py", "patch-controlcenter-wifi-names.py"):
            subprocess.run([sys.executable, str(HERE / patch), str(cc)], capture_output=True, check=False)
        subprocess.run([sys.executable, str(HERE / "patch-wifi-menu.py"), str(PLASMOIDS)], capture_output=True, check=False)


def settings_on_screen(tree):
    """System Settings put itself back where it last was. On a screen with a different
    shape (the laptop's, lower than the others) that left half the window off the
    screen. A KWin rule centers it on the screen it opens on (the Control Center's
    right-click settings, Settings from the menu), whole. Only as it opens: later it can
    still move (kali-looks-settings brings it to the screen you are using)."""
    path = Path(tree) / "kwinrulesrc"
    if not path.exists():
        path.write_text("")
    cfg = KConfig(path)
    rule = "kali-looks-settings-centered"
    rules = [r for r in (cfg.get(["General"], "rules") or "").split(",") if r]
    if rule not in rules:
        rules.append(rule)
    cfg.set(["General"], "rules", ",".join(rules))
    cfg.set(["General"], "count", str(len(rules)))
    for k, v in (("Description", "System Settings opens whole, centered on its screen"),
                 ("wmclass", "systemsettings"), ("wmclassmatch", "1"), ("wmclasscomplete", "false"),
                 ("types", "1"), ("ignoregeometry", "true"), ("ignoregeometryrule", "3"),
                 ("placement", "5"), ("placementrule", "2")):
        cfg.set([rule], k, v)
    if cfg.save():
        log("System Settings opens whole on its screen")


def mac_cursor(tree):
    """The Mac pointer is kept in this look's kcminputrc. With no cursorTheme there,
    Plasma falls back to the system default (Windows 7's Aero arrow), so every login
    makes sure one is set. A pointer you picked yourself in Settings is left alone."""
    path = Path(tree) / "kcminputrc"
    cfg = KConfig(path) if path.exists() else None
    if cfg is None:
        path.write_text("")
        cfg = KConfig(path)
    if cfg.get(["Mouse"], "cursorTheme"):
        return
    cfg.set(["Mouse"], "cursorTheme", "MacTahoeLiquidKde")
    cfg.set(["Mouse"], "cursorSize", "24")
    if cfg.save():
        log("Mac pointer set (it was missing)")


def cursor_for_chromium():
    """Chrome, the Claude app, Discord and other Chromium/Electron apps look for cursor
    themes in ~/.icons and /usr/share/icons only, not in ~/.local/share/icons where the
    Tahoe cursors are. Not finding them, they fell back to the system default (Windows
    7's Aero cursors): a white Windows hand over links, a Windows I-beam over text. A
    link in ~/.icons lets them find the Mac cursors."""
    theme = HOME / ".local/share/icons/MacTahoeLiquidKde"
    link = HOME / ".icons/MacTahoeLiquidKde"
    if not theme.is_dir() or (link.is_symlink() and link.resolve() == theme.resolve()) or (link.exists() and not link.is_symlink()):
        return
    link.parent.mkdir(exist_ok=True)
    if link.is_symlink():
        link.unlink()
    link.symlink_to(theme)
    log("Mac cursors in Chrome and Electron apps too")


def look_picker():
    """Desktop Look (look-picker.py): plain macOS Tahoe, Storybook or Adventure Tale, from
    Control Center → Look, Launchpad or `kali-looks-look-picker`."""
    bin_ = HOME / ".local/bin/kali-looks-look-picker"
    script = f'#!/bin/sh\n# kali-looks: Desktop Look\nexec python3 "{HERE / "look-picker.py"}" "$@"\n'
    if not bin_.is_file() or bin_.read_text() != script:
        bin_.parent.mkdir(parents=True, exist_ok=True)
        bin_.write_text(script)
        bin_.chmod(0o755)
    app = HOME / ".local/share/applications/kali-looks-look-picker.desktop"
    entry = ("[Desktop Entry]\nType=Application\nName=Desktop Look\n"
             "Comment=Dress the Mac desktop: macOS Tahoe, Storybook, Adventure Tale, Seasons or Pixel Quest\n"
             f"Exec={bin_}\nIcon=preferences-desktop-theme\nCategories=Settings;DesktopSettings;\n"
             "Keywords=theme;look;storybook;adventure;seasons;pixel;quest;wallpaper;skin;\nStartupNotify=true\n")
    if not app.is_file() or app.read_text() != entry:
        app.parent.mkdir(parents=True, exist_ok=True)
        app.write_text(entry)
    subprocess.run([sys.executable, str(HERE / "patch-controlcenter-look.py")], check=False)


def storybook(arg):
    """The look's skin (storybook/storybook.py: Storybook, Adventure Tale or none; picked
    in Desktop Look or with `looks skin`). Never stops the session from starting."""
    subprocess.run([sys.executable, str(HERE / "storybook/storybook.py"), str(arg)], check=False)


def main():
    if sys.argv[1:] == ["--screens"]:
        screens_live()
        wallpaper_repaint()
        return
    if sys.argv[1:] == ["--wallpaper"]:
        wallpaper_sync()
        return
    if sys.argv[1:] == ["--scale"]:
        scale_live()
        return
    if sys.argv[1:] == ["--live"]:
        # once the session is up: the watchers on, then every screen checked
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
        subprocess.run(["systemctl", "--user", "start", "kali-looks-tahoe-screens.path",
                        "kali-looks-tahoe-wallpaper.path", "kali-looks-tahoe-scale.path"], check=False)
        # after the session's DISPLAY is known: restart picks it up
        subprocess.run(["systemctl", "--user", "restart", "kali-looks-tahoe-dock-shots.service"], check=False)
        screens_live()
        wallpaper_sync()
        place_widgets()
        storybook("--live")
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    tree = sys.argv[1]
    screens_watcher(tree)
    install_plasmoids()
    install_widget_pack()
    widget_style_menu()
    install_widgets()
    menu_shots(tree)
    widget_gallery(Path(tree) / ".home/.local/share/plasma/shells/org.kde.plasma.desktop")
    kvantum(tree)
    glass(tree)
    no_windows_effects(tree)
    keep_compositing(tree)
    settings_on_screen(tree)
    settings_forward()
    mac_cursor(tree)
    cursor_for_chromium()
    no_bell()
    wallpaper_defaults()
    menu_bar(tree)
    desktop_menu(tree)
    dock(tree)
    dock_minimized(tree)
    dock_hover()
    dock_labels()
    recent_menu()
    dock_dots()
    spotlight(tree)
    finder_names(tree)
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "lockscreen.py"), tree])
    look_picker()
    # the smaller things: Finder first in the Dock, its shelf, shadows, icons, names
    subprocess.run([sys.executable, str(HERE / "mac-details.py"), tree], check=False)
    storybook(tree)


if __name__ == "__main__":
    main()

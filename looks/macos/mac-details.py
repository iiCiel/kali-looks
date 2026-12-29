#!/usr/bin/env python3
"""kali-looks: the smaller things that set a real macOS 26 Tahoe apart, each checked
against screenshots of the real thing (512pixels.net's Aqua Screenshot Library).

  Dock      Finder first, always; a frosted shelf you can see; no speaker badges;
            the Trash's menu is Open and Empty Trash…
  menus     a check mark beside what's on, not a box
  apps      by their Mac names: Terminal, Photos, Preview, Activity Monitor…
  windows   all four corners round (on X11 too) and the Mac's soft shadow
  icons     every app icon in Tahoe's rounded square; aliases with an arrow, not italics

  mac-details.py <look config tree>     before every macOS Tahoe session, and after setup
Every step checks first and changes nothing when it's already right.
"""
import gzip
import importlib.util
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
DATA = HOME / ".local/share/kali-looks"
PLASMOIDS = HOME / ".local/share/plasma/plasmoids"
spec = importlib.util.spec_from_file_location("tahoe_finish", HERE / "tahoe-finish.py")
tahoe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tahoe)
KConfig, TAHOE, ICONTASKS = tahoe.KConfig, tahoe.TAHOE, tahoe.ICONTASKS
APPLETS = "plasma-org.kde.plasma.desktop-appletsrc"
FINDER = "applications:org.kde.dolphin.desktop"
APPS = "applications:org.kde.mac-tahoe-liquid-kde.apps.desktop"


def log(msg):
    print(f"mac-details: {msg}")


def write(path, text, mode=None):
    path = Path(path)
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if mode:
        path.chmod(mode)
    return True


def programs():
    """the Mac windows the menus open"""
    for name in ("force-quit", "empty-trash", "app-store"):
        dst = HOME / ".local/bin" / f"kali-looks-{name}"
        if write(dst, (HERE / name).read_text(encoding="utf-8"), 0o755):
            log(f"installed {dst.name}")
    write(HOME / ".local/share/applications/kali-looks-force-quit.desktop",
          "[Desktop Entry]\nType=Application\nName=Force Quit Applications\nIcon=process-stop\n"
          f"Exec={HOME}/.local/bin/kali-looks-force-quit\nNoDisplay=true\nStartupNotify=false\n")


def dock(tree):
    path = Path(tree) / APPLETS
    if not path.exists():
        return
    cfg = KConfig(path)
    for cid in cfg.children("Containments"):
        for a in cfg.children("Containments", str(cid), "Applets"):
            c = ["Containments", str(cid), "Applets", str(a)]
            if cfg.get(c, "plugin") != ICONTASKS:
                continue
            c += ["Configuration", "General"]
            pins = [p for p in (cfg.get(c, "launchers", "") or "").split(",") if p]
            if pins:
                # Finder can't be taken out of a Mac's Dock; Apps comes right after it
                # (the Dock itself writes Finder's pin as preferred://filemanager)
                finder = [p for p in pins if p in (FINDER, "preferred://filemanager")][:1] or [FINDER]
                rest = [p for p in pins if p not in (FINDER, "preferred://filemanager")]
                rest.sort(key=lambda p: p != APPS)
                cfg.set(c, "launchers", ",".join(finder + rest))
            cfg.set(c, "indicateAudioStreams", "false")
    if cfg.save():
        log("Dock: Finder first, no speaker badges")


# How solid the Dock's frosted shelf is. The Tahoe Shell's settings change the theme's plain
# panel tiles, but a Dock at the bottom is drawn with the "south" ones, which it leaves at
# 1.5%: no shelf to see. (Its generator copies this file for the Dock, so it runs after.)
SHELF = {"Light": 0.32, "Dark": 0.24}


def south_tiles(svg, opacity):
    """every south-* tile's fill at this opacity"""
    out, depth, inside = [], 0, False
    for line in svg.splitlines(keepends=True):
        # the tiles are top-level groups (or a plain rect) named south-<tile>
        if re.search(r'id="south-(?!hint|mask|active)', line):
            inside = True
            depth = 0
        if inside:
            line = re.sub(r"(?<![-\w])opacity:(?:0?\.\d+)(?=;fill:#(?:ffffff|000000))", f"opacity:{opacity}", line)
            depth += len(re.findall(r"<g\b", line)) - line.count("</g>")
            if depth <= 0:
                inside = False
        out.append(line)
    return "".join(out)


def dock_shelf(tree):
    themes = HOME / ".local/share/plasma/desktoptheme"
    changed = False
    for mode, opacity in SHELF.items():
        path = themes / f"MacTahoeLiquidKde-{mode}/widgets/panel-background.svgz"
        if not path.exists():
            continue
        svg = gzip.open(path).read().decode("utf-8")
        new = south_tiles(svg, opacity)
        if new != svg:
            path.write_bytes(gzip.compress(new.encode("utf-8"), mtime=0))
            changed = True
    kwinrc = Path(tree) / "kwinrc"
    script = tahoe.GLASS_SCRIPT
    if not changed or not kwinrc.exists() or not script.exists():
        return
    materials = KConfig(kwinrc).get(["Effect-liquidglass"], "ComponentMaterials", "")
    r = subprocess.run([sys.executable, str(script), "--apply"], input=materials, capture_output=True,
                       text=True, env=dict(os.environ, XDG_CONFIG_HOME=str(tree)), timeout=120)
    for cache in (HOME / ".cache").glob("plasma_theme_MacTahoeLiquidKde*.kcache"):
        cache.unlink(missing_ok=True)
    (HOME / ".cache/ksvg-elements").unlink(missing_ok=True)
    log("Dock: frosted shelf" if r.returncode == 0 else "Dock: shelf not changed: " + (r.stderr or r.stdout).strip()[:300])


MENU_MARK = "kali-looks: Dock item menu"
# Plasma adds its own entries to every widget's menu; a Mac's Dock items don't have them.
# The Dock's divider still offers them (Configure, Edit Widgets…, Show Panel Configuration).
MENU_TAIL = """    function plasmaActions(show: bool): void {
        const theirs = [Plasmoid.internalAction("configure"), Plasmoid.internalAction("alternatives"), Plasmoid.internalAction("remove"),
                        Plasmoid.containment?.internalAction("configure"), Plasmoid.containment?.internalAction("add widgets")];
        theirs.forEach(action => { if (action) { action.visible = show; action.enabled = show; } });
    }
    Connections {
        target: Plasmoid
        function onContextualActionsAboutToShow() { root.plasmaActions(false); giveBack.restart(); }
    }
    Timer { id: giveBack; interval: 1500; onTriggered: root.plasmaActions(true) }
"""
DOCK_MENUS = {
    "trashcan": f"""    // {MENU_MARK}: Open and Empty Trash…, as on a Mac
    Plasmoid.contextualActions: [
        PlasmaCore.Action {{
            text: i18n("Open")
            onTriggered: Plasmoid.activated()
        }},
        PlasmaCore.Action {{ isSeparator: true }},
        PlasmaCore.Action {{
            text: i18n("Empty Trash…")
            enabled: root.hasContents && !root.emptying
            onTriggered: executable.exec("\\"$HOME/.local/bin/kali-looks-empty-trash\\"")
        }}
    ]
""",
    "downloads": f"""    // {MENU_MARK}: Open “Downloads”, as on a Mac
    Plasmoid.contextualActions: [
        PlasmaCore.Action {{
            text: i18n("Open “Downloads”")
            onTriggered: openDownloads.trigger()
        }}
    ]
""",
}


def dock_menus():
    for name, menu in DOCK_MENUS.items():
        qml = PLASMOIDS / (TAHOE + name) / "contents/ui/main.qml"
        if not qml.exists() or MENU_MARK in (s := qml.read_text()):
            continue
        n, count = re.subn(r"    Plasmoid\.contextualActions: \[(?:[^\n\]]*\]\n|\n.*?\n    \]\n)", lambda _: menu + MENU_TAIL, s, count=1, flags=re.S)
        if count == 1 and "id: root\n" in s:
            qml.write_text(n)
            log(f"Dock: {name}'s menu")
        else:
            log(f"Dock: {name} changed upstream; its menu is Plasma's")


# --- Notification Center: the clock opens it, widgets under the notifications ----------------
CENTER_MARK = "kali-looks-notification-center"
CENTER = {
    TAHOE + "controlcenter/contents/ui/PanelCalendar.qml": [
        ('import "ControlStyle.js" as Style\n',
         'import "ControlStyle.js" as Style\nimport "../../../org.kde.mac-tahoe-liquid-kde.notifications/contents/ui" as Center // ' + CENTER_MARK + "\n"),
        ("    readonly property Item face:",
         "    // the clock opens Notification Center; the calendar alone only without it\n"
         "    function openCenter(): void {\n"
         "        const host = Center.NotificationPopups.host;\n"
         "        if (host?.toggleCenter) host.toggleCenter(); else popup.visible = !popup.visible;\n    }\n"
         "    readonly property Item face:"),
        ("        onClicked: popup.visible = !popup.visible\n", "        onClicked: calendar.openCenter()\n"),
        ("onPressAction: popup.visible = !popup.visible", "onPressAction: calendar.openCenter()"),
        ("onSpacePressed: popup.visible = !popup.visible", "onSpacePressed: calendar.openCenter()"),
        ("onReturnPressed: popup.visible = !popup.visible", "onReturnPressed: calendar.openCenter()"),
    ],
    # a Mac's banner has the title and the text; the app is its icon
    TAHOE + "controlcenter/contents/ui/NotificationCard.qml": [
        ('row.model.applicationName || ""\n                    visible: text.length > 0\n',
         'row.model.applicationName || ""\n                    visible: text.length > 0 && (!row.model.summary || row.model.isGroup && row.model.isGroupExpanded) // ' + CENTER_MARK + "\n"),
    ],
    TAHOE + "controlcenter/contents/ui/ControlCommands.qml": [
        ("Component.invokeShortcut Overview\"", "Component.invokeShortcut 'Mission Control'\" /* " + CENTER_MARK + " */"),
    ],
}


def notification_center():
    """A click on the clock: notifications, then widgets (notificationcenter/)."""
    folder = PLASMOIDS / (TAHOE + "notifications") / "contents/ui"
    if not folder.is_dir():
        return
    write(folder / "CenterWidgets.qml", (HERE / "notificationcenter/CenterWidgets.qml").read_text(encoding="utf-8"))
    qmldir = folder / "qmldir"
    if "CenterWidgets" not in qmldir.read_text():
        qmldir.write_text(qmldir.read_text().rstrip() + "\nCenterWidgets 1.0 CenterWidgets.qml\n")
    main = folder / "main.qml"
    s = main.read_text(encoding="utf-8")
    start = "    Native.NotificationBanner {\n        id: popup\n"
    if CENTER_MARK not in s:
        if s.count(start) != 1:
            log("Notification Center changed upstream, left alone")
            return
        main.write_text(s[:s.index(start)] + (HERE / "notificationcenter/popup.qml.in").read_text(encoding="utf-8"), encoding="utf-8")
        log("Notification Center: notifications and widgets")
    for name, edits in CENTER.items():
        qml = PLASMOIDS / name
        s = qml.read_text(encoding="utf-8")
        if CENTER_MARK in s:
            continue
        missing = [old for old, _ in edits if s.count(old) != 1]
        if missing:
            log(f"Notification Center: {name} changed upstream, left alone")
            continue
        for old, new in edits:
            s = s.replace(old, new)
        qml.write_text(s, encoding="utf-8")
        log(f"Notification Center: {qml.name}")


# --- the desktop's own menu, and aliases' names ---------------------------------------------
DESKTOP_MENU = """    // kali-looks: the Mac's desktop menu
    Support.DataSource {
        id: finder
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }
    PlasmaCore.Action {
        id: newFolderAction
        text: i18n("New Folder")
        icon.name: "folder-new"
        onTriggered: finder.connectSource("cd \\"$(xdg-user-dir DESKTOP)\\" && n='untitled folder' && i=2 && while [ -e \\"$n\\" ]; do n=\\"untitled folder $i\\"; i=$((i+1)); done && mkdir \\"$n\\"")
    }
    PlasmaCore.Action {
        id: infoAction
        text: i18n("Get Info")
        icon.name: "documentinfo"
        onTriggered: finder.connectSource("gdbus call --session --dest org.freedesktop.FileManager1 --object-path /org/freedesktop/FileManager1 --method org.freedesktop.FileManager1.ShowItemProperties \\"['file://$(xdg-user-dir DESKTOP)']\\" '' && sleep 0.4 && wmctrl -a 'Properties for'")
    }
    PlasmaCore.Action {
        id: wallpaperAction
        text: i18n("Change Wallpaper…")
        icon.name: "insert-image"
        onTriggered: Plasmoid.containment.configureRequested(Plasmoid)
    }
    PlasmaCore.Action {
        id: widgetsAction
        text: i18n("Edit Widgets…")
        icon.name: "view-grid-symbolic"
        onTriggered: Plasmoid.internalAction("add widgets").trigger()
    }
    PlasmaCore.Action {
        id: cleanUpAction
        text: i18n("Clean Up")
        icon.name: "view-sort"
        onTriggered: { folderView.cleanUp(); }
    }
    PlasmaCore.Action { id: folderSeparator; isSeparator: true }
"""
DESKTOP_EDITS = {
    "FolderViewLayer.qml": [
        ("import org.kde.kirigami as Kirigami\n", "import org.kde.kirigami as Kirigami\nimport org.kde.plasma.plasma5support as Support\n"),
        ('text: i18nc("@item:inmenu opens submenu with view options like sorting", "Icons")', 'text: Plasmoid.isContainment ? i18n("Show View Options") : i18nc("@item:inmenu opens submenu with view options like sorting", "Icons")'),
        ("    Component.onCompleted: {\n        if (!Plasmoid.isContainment) {\n            label", DESKTOP_MENU + "\n    Component.onCompleted: {\n        if (!Plasmoid.isContainment) {\n            label"),
        ("        for (let i = 0, len = sharedActions.length; i < len; i++) {\n            const actionName = sharedActions[i];\n            const modelAction = folderView.model.action(actionName);\n            Plasmoid.contextualActions.push(modelAction)",
         "        if (Plasmoid.isContainment) {\n"
         "            const paste = folderView.model.action(\"paste\");\n"
         "            Plasmoid.contextualActions = [newFolderAction, paste, folderSeparator, infoAction, wallpaperAction, widgetsAction, actionSeparator, cleanUpAction, viewPropertiesAction];\n"
         "            Plasmoid.contextualActionsAboutToShow.connect(() => { folderView.model.updateActions(); paste.visible = paste.enabled; });\n"
         "            Plasmoid.contextualActionsAboutToShow.connect(folderView.model.clearSelection);\n"
         "            return;\n        }\n\n"
         "        for (let i = 0, len = sharedActions.length; i < len; i++) {\n            const actionName = sharedActions[i];\n            const modelAction = folderView.model.action(actionName);\n            Plasmoid.contextualActions.push(modelAction)"),
    ],
    "FolderView.qml": [("    property alias perStripe: positioner.perStripe\n",
                        "    property alias perStripe: positioner.perStripe\n    function cleanUp(): void { positioner.reset(); }\n")],
    # an alias has an arrow on its icon, not a slanted name
    "FolderItemDelegate.qml": [("font.italic: main.isLink", "font.italic: false")],
}


# the alias badge: a black arrow on a white tile
ALIAS = """<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="{0}" viewBox="0 0 22 22">
<!-- kali-looks: the Mac's alias badge -->
<rect x="1" y="1" width="20" height="20" rx="4.5" fill="#fff" stroke="#000" stroke-opacity=".18" stroke-width=".8"/>
<path d="M5.4 17.2C5 11.4 8 8.2 12.2 8V4.8l5.6 5.3-5.6 5.3v-3.3c-3-.1-5.200 1.200-6.800 5.100z" fill="#111"/>
</svg>
"""


def desktop(tree):
    """The desktop's right-click menu in the Mac's words and order. Plasma's own desktop,
    copied with a few edits into the folder only this look reads."""
    system = Path("/usr/share/plasma/plasmoids/org.kde.desktopcontainment")
    own = DATA / "mac-names/plasma/plasmoids/org.kde.desktopcontainment"
    if not system.is_dir():
        return
    changed = False
    kept = set()
    for src in sorted(p for p in system.rglob("*") if p.is_file()):
        rel = src.relative_to(system)
        kept.add(rel)
        data = src.read_bytes()
        edits = DESKTOP_EDITS.get(src.name) if src.parent.name == "ui" else None
        if edits:
            s = data.decode("utf-8")
            if any(s.count(old) != 1 for old, _ in edits):
                log(f"desktop menu: Plasma's {src.name} changed; left as it is")
            else:
                for old, new in edits:
                    s = s.replace(old, new)
                data = s.encode("utf-8")
        dst = own / rel
        if not dst.exists() or dst.read_bytes() != data:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            changed = True
    for old in own.rglob("*"):
        if old.is_file() and old.relative_to(own) not in kept:
            old.unlink()
    for theme in (HOME / ".local/share/icons").glob("MacTahoeLiquidKde-Icons*"):
        for link in theme.glob("emblems/*/emblem-symbolic-link.svg"):
            size = link.parent.name if link.parent.name.isdigit() else "22"
            art = ALIAS.format(size)
            if link.is_symlink() or link.read_text(encoding="utf-8", errors="replace") != art:
                link.unlink()
                link.write_text(art, encoding="utf-8")
                changed = True
    # everything is in that menu now; Plasma's own entries would come a second time
    rc = Path(tree) / APPLETS
    if rc.exists():
        cfg = KConfig(rc)
        for n in ("0", "1"):
            group = ["ActionPlugins", n, "RightButton;NoModifier"]
            for key in ("add widgets", "configure"):
                cfg.set(group, key, "false")
        cfg.save()
    if changed:
        log("desktop: the Mac's right-click menu, plain alias names")


# --- Finder's toolbar ----------------------------------------------------------------------
TOOLBAR = """<ToolBar noMerge="1" name="mainToolBar">
        <text context="@title:menu">Main Toolbar</text>
        <Action name="go_back" />
        <Action name="go_forward" />
        <Action name="url_navigators" />
        <Action name="icons" />
        <Action name="compact" />
        <Action name="details" />
        <Separator name="kali_looks_views" />
        <Action name="sort" />
        <Action name="hamburger_menu" />
        <Action name="toggle_search" />
    </ToolBar>"""


def finder_toolbar():
    """Back and forward, the folder, the views side by side, sort, more, search: Finder's
    order. Dolphin keeps its layout inside the program; this look gets an edited copy."""
    exe = Path("/usr/bin/dolphin")
    own = DATA / "mac-names/kxmlgui5/dolphin/dolphinui.rc"
    if not exe.exists():
        return
    stamp = f"<!-- kali-looks {int(exe.stat().st_mtime)} {zlib.crc32(TOOLBAR.encode())} 2 -->"
    if own.exists() and stamp in own.read_text(encoding="utf-8"):
        return
    data, at, magic, layout = exe.read_bytes(), -1, b"\x28\xb5\x2f\xfd", None
    while layout is None and (at := data.find(magic, at + 1)) >= 0:
        out = subprocess.run(["zstd", "-dc"], input=data[at:at + 100000], capture_output=True).stdout
        if b'<gui name="dolphin"' in out and b"split_view" in out and b'position="Bottom"' not in out:
            layout = out.decode("utf-8")
    if not layout:
        own.unlink(missing_ok=True)
        log("Finder: Dolphin's toolbar not found; it stays as it is")
        return
    layout, bars = re.subn(r"<ToolBar[^>]*name=\"mainToolBar\".*?</ToolBar>", lambda _: TOOLBAR, layout, count=1, flags=re.S)
    layout, versions = re.subn(r'(<gui name="dolphin" version=")(\d+)', lambda m: m[1] + str(int(m[2]) + 1), layout, count=1)
    layout = layout.replace('<ActionProperties scheme="Default">', '<ActionProperties scheme="Default">\n        <Action priority="0" name="sort"/>', 1)
    if bars and versions and layout.rstrip().endswith("</gui>"):
        write(own, layout.rstrip() + "\n" + stamp + "\n")
        log("Finder: the Mac's toolbar")


# --- the desktop's own windows (About This Mac, Desktop Folder Settings) ---------------------
RULE = "kali-looks-desktop-windows"


def desktop_windows(tree):
    """They belong to Finder: no "Plasma" in the menu bar and no icon of their own in the Dock."""
    rc = Path(tree) / "kwinrulesrc"
    if not rc.exists():
        rc.write_text("", encoding="utf-8")
    cfg = KConfig(rc)
    rules = [r for r in (cfg.get(["General"], "rules") or "").split(",") if r]
    if RULE in rules:
        return
    for key, value in (("Description", "Desktop windows (kali-looks)"), ("wmclass", "plasmashell"), ("wmclassmatch", "1"),
                       ("types", "1"), ("skiptaskbar", "true"), ("skiptaskbarrule", "2")):
        cfg.set([RULE], key, value)
    cfg.set(["General"], "rules", ",".join(rules + [RULE]))
    cfg.set(["General"], "count", str(len(rules) + 1))
    cfg.save()
    log("desktop windows: Finder's, not Plasma's")


# --- System Settings: this look's own themes, and nothing from the Windows looks -----------
def settings(tree):
    rc = Path(tree) / "kdeglobals"
    if not rc.exists():
        return
    cfg = KConfig(rc)
    for key, theme in (("DefaultLightLookAndFeel", "light"), ("DefaultDarkLookAndFeel", "dark")):
        if cfg.get(["KDE"], key) is None:
            cfg.set(["KDE"], key, "org.kde.mac-tahoe-liquid-kde." + theme)
    cfg.set(["KDE Control Module Restrictions"], "kcm_aeroshellsddm", "false")
    if cfg.save():
        log("System Settings: Tahoe's light and dark; no AeroShell page")


# --- menus: a check mark, not a box ------------------------------------------------------
CHECK_MARK = "kali-looks-menu-check"


def menu_checks(tree):
    """A Mac menu puts a plain check mark beside what's on and nothing beside what's off;
    the theme drew check boxes and radio buttons there."""
    for svg in sorted((Path(tree) / "Kvantum").glob("*/*.svg")):
        s = svg.read_text(encoding="utf-8")
        if CHECK_MARK in s or 'id="menu-checkbox-checked-focused"' not in s:
            continue
        ink = "#ffffff" if "Dark" in svg.stem else "#1d1d1f"
        x = -2000

        def element(name, color):
            nonlocal x
            x += 40
            check = (f'<path d="m {x + 3.6},8.4 3,3.5 5.6,-8" style="fill:none;stroke:{color};stroke-width:1.7;'
                     f'stroke-linecap:round;stroke-linejoin:round" />' if color else "")
            return (f'<g id="{name}"><rect x="{x}" y="0" width="16" height="16" class="{CHECK_MARK}" '
                    f'style="fill:#ffffff;fill-opacity:0.004" />{check}</g>')
        new = s
        parts = []
        for kind in ("checkbox", "radio"):
            for state, color in (("normal", None), ("focused", None), ("checked-normal", ink), ("checked-focused", "#ffffff")):
                name = f"menu-{kind}-{state}"
                if f'id="{name}"' not in new:
                    continue
                new = new.replace(f'id="{name}"', f'id="old-{name}"')
                parts.append(element(name, color))
        end = new.rindex("</")
        svg.write_text(new[:end] + "\n".join(parts) + "\n" + new[end:], encoding="utf-8")
        log(f"menus: check marks in {svg.stem}")


ARROW_MARK = "kali-looks-chevron"


def chevrons(tree):
    """Submenus, folders in a list and sorted columns: a thin chevron, not a filled triangle."""
    points = {"right": "6,3.5 10.5,8 6,12.5", "left": "10,3.5 5.5,8 10,12.5", "down": "3.5,6 8,10.5 12.5,6", "up": "3.5,10 8,5.5 12.5,10"}
    for svg in sorted((Path(tree) / "Kvantum").glob("*/*.svg")):
        s = svg.read_text(encoding="utf-8")
        ink = "#ffffff" if "Dark" in svg.stem else "#1d1d1f"
        x, parts = -4000 - 800 * s.count(ARROW_MARK), []
        # "tarrow" is the white one Kvantum draws on a colored row
        for kind, way, state in itertools.product(("arrow", "tarrow", "flat-arrow"), points, ("normal", "focused", "pressed", "toggled", "disabled")):
            line, name = points[way], f"{kind}-{way}-{state}"
            if f'id="{name}"' not in s or f'id="old-{name}"' in s:
                continue
            s = s.replace(f'id="{name}"', f'id="old-{name}"')
            x += 40
            color = "#ffffff" if kind != "arrow" or state in ("focused", "toggled") and way == "right" else ink
            parts.append(f'<g id="{name}" transform="translate({x},0)"><rect width="16" height="16" class="{ARROW_MARK}" style="fill:#ffffff;fill-opacity:0.004" />'
                         f'<polyline points="{line}" style="fill:none;stroke:{color};stroke-opacity:{0.3 if state == "disabled" else 0.75};stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round" /></g>')
        if parts:
            end = s.rindex("</")
            svg.write_text(s[:end] + "\n".join(parts) + "\n" + s[end:], encoding="utf-8")
            log(f"menus: chevrons in {svg.stem}")


# --- apps by their Mac names -------------------------------------------------------------
# The icon theme already draws these as their Mac counterparts. The names only apply in this
# look: the entries sit in the look's own folder, first in XDG_DATA_DIRS for its session.
NAMES = {
    "org.kde.konsole": "Terminal", "org.kde.gwenview": "Photos", "mpv": "QuickTime Player",
    "firefox-esr": "Firefox", "xfce4-taskmanager": "Activity Monitor", "org.kde.okular": "Preview",
    "org.kde.kate": "TextEdit", "org.kde.spectacle": "Screenshot", "mate-calc": "Calculator",
    "org.gnome.DiskUtility": "Disk Utility", "org.kde.kinfocenter": "System Information",
    "org.kde.plasma.emojier": "Emoji & Symbols",
}
NAMES_ENV = """# kali-looks: apps by their Mac names (mac-details.py), in the macOS Tahoe look only
case ":$XDG_DATA_DIRS:" in
  *":{data}:"*) ;;
  *) export XDG_DATA_DIRS="{data}:${{XDG_DATA_DIRS:-/usr/local/share:/usr/share}}" ;;
esac
"""


def app_names(tree):
    data = DATA / "mac-names"
    changed = False
    for app, name in NAMES.items():
        system, own = Path(f"/usr/share/applications/{app}.desktop"), data / f"applications/{app}.desktop"
        if not system.exists():
            if own.exists():
                own.unlink()
                changed = True
            continue
        lines, group = [], ""
        for line in system.read_text(encoding="utf-8").splitlines():
            if line.startswith("["):
                group = line
            if group == "[Desktop Entry]":
                if re.match(r"Name\[[^\]]+\]=", line):
                    continue
                if line.startswith("Name="):
                    line = f"Name={name}\nX-KDE-Keywords={line[5:]}"
                elif line.startswith("X-KDE-Keywords="):
                    continue
            lines.append(line)
        changed |= write(own, f"# kali-looks: made from {system}\n" + "\n".join(lines) + "\n")
    write(Path(tree) / "plasma-workspace/env/kali-looks-names.sh", NAMES_ENV.format(data=data))
    if changed:
        log("apps: Mac names (Terminal, Photos, Preview, Activity Monitor…)")


def windows(tree):
    subprocess.run([sys.executable, str(HERE / "window-shadows.py")], check=False)
    units = Path(tree) / "systemd/user"
    plugins = DATA / "qt-plugins"
    drop = ("# kali-looks: this look's own builds (X11 round corners, the menu bar, the Dock, the volume\n"
            "# display) come first\n"
            f"[Service]\nEnvironment=QT_PLUGIN_PATH={plugins}\nEnvironment=QML_IMPORT_PATH={DATA / 'qml'}\n")
    for unit in ("plasma-kwin_x11.service", "plasma-plasmashell.service"):
        old = units / f"{unit}.d/kali-looks-corners.conf"
        old.unlink(missing_ok=True)
        if write(units / f"{unit}.d/kali-looks-plugins.conf", drop):
            log(f"{unit} loads kali-looks' own plugins")


def icons():
    subprocess.run([sys.executable, str(HERE / "squircle-icons.py")], check=False, stderr=subprocess.DEVNULL)


def volume_display():
    """Volume and brightness under the menu bar's right end, as in Tahoe (osd/)."""
    system = Path("/usr/lib/x86_64-linux-gnu/qt6/qml/org/kde/plasma/workspace/osd")
    own = DATA / "qml/org/kde/plasma/workspace/osd"
    lib = system / "libplasmashell_osd.so"
    if not lib.exists():
        shutil.rmtree(own, ignore_errors=True)     # Plasma changed: its own display then
        return
    changed = False
    for f in ("qmldir", "Osd.qml", "OsdItem.qml"):
        changed |= write(own / f, (HERE / "osd" / f).read_text(encoding="utf-8"))
    for link, target in ((own / lib.name, lib),
                         (own / "symbols", PLASMOIDS / (TAHOE + "controlcenter") / "contents/ui/symbols")):
        if not link.is_symlink() or os.readlink(link) != str(target):
            link.unlink(missing_ok=True)
            link.symlink_to(target)
            changed = True
    if changed:
        log("volume and brightness display: under the menu bar, as in Tahoe")


SWITCHER = "org.kalilooks.tahoe.switcher"


def app_table():
    """window class -> [name, icon] for every app, by desktop id and StartupWMClass"""
    table = {}
    dirs = [DATA / "mac-names", HOME / ".local/share", HOME / ".local/share/flatpak/exports/share",
            Path("/var/lib/flatpak/exports/share"), Path("/usr/local/share"), Path("/usr/share")]
    for base in dirs:
        for entry in sorted((base / "applications").glob("*.desktop")):
            text = entry.read_text(encoding="utf-8", errors="replace").split("\n[Desktop Action", 1)[0]
            name = re.search(r"(?m)^Name=(.+)$", text)
            icon = re.search(r"(?m)^Icon=(.+)$", text)
            if not name or re.search(r"(?m)^Hidden=true", text):
                continue
            wm = re.search(r"(?m)^StartupWMClass=(.+)$", text)
            app = [name[1].strip(), icon[1].strip() if icon else ""]
            keys = [entry.stem] + ([wm[1].strip()] if wm else [])
            if not re.search(r"(?m)^NoDisplay=true", text):
                keys.append(entry.stem.split(".")[-1])
            for key in keys:
                table.setdefault(key.lower(), app)
    return table


def switcher(tree):
    """Alt+Tab as a Mac's Command-Tab: apps, not windows (switcher/)."""
    changed = False
    # KWin on X11 keeps its own data folder; Wayland's and older ones use "kwin"
    for kind in ("kwin-x11", "kwin-wayland", "kwin"):
        own = HOME / ".local/share" / kind / "tabbox" / SWITCHER
        for f in ("metadata.json", "contents/ui/main.qml"):
            changed |= write(own / f, (HERE / "switcher" / f).read_text(encoding="utf-8"))
        write(own / "contents/ui/apps.js", ".pragma library\nvar byClass = " + json.dumps(app_table(), ensure_ascii=False, sort_keys=True) + ";\n")
    kwinrc = Path(tree) / "kwinrc"
    if kwinrc.exists():
        cfg = KConfig(kwinrc)
        if cfg.get(["TabBox"], "LayoutName") is None or changed:
            for key, value in (("LayoutName", SWITCHER), ("ApplicationsMode", "1"), ("HighlightWindows", "false"),
                               ("ShowTabBox", "true"), ("DesktopMode", "0")):
                cfg.set(["TabBox"], key, value)
        if cfg.save():
            log("Alt+Tab: the Mac's app switcher")


MISSION = "org.kalilooks.tahoe.missioncontrol"


def mission_control(tree):
    """Mission Control and App Expose (missioncontrol/), a KWin effect on in this look only."""
    changed = False
    for kind in ("kwin-x11", "kwin-wayland"):
        own = HOME / ".local/share" / kind / "effects" / MISSION
        for f in ("metadata.json", "contents/ui/main.qml"):
            changed |= write(own / f, (HERE / "missioncontrol" / f).read_text(encoding="utf-8"))
    kwinrc = Path(tree) / "kwinrc"
    if kwinrc.exists():
        cfg = KConfig(kwinrc)
        if cfg.get(["Plugins"], MISSION + "Enabled") is None:
            cfg.set(["Plugins"], MISSION + "Enabled", "true")
        changed |= bool(cfg.save())
    if changed:
        log("Mission Control: desktops along the top, windows over the wallpaper")


RUNNER = """[Desktop Entry]
# kali-looks: files in Spotlight (spotlight/files-runner), the macOS Tahoe look only
Name=Files
Comment=Finds your files by name
Type=Service
Icon=system-file-manager
X-KDE-PluginInfo-Name=kali-looks-files
X-KDE-PluginInfo-EnabledByDefault=true
X-Plasma-API=DBus
X-Plasma-DBusRunner-Service=io.github.iiciel.kalilooks.files
X-Plasma-DBusRunner-Path=/runner
X-Plasma-Request-Actions-Once=true
X-Plasma-Runner-Min-Letter-Count=2
"""


def spotlight(tree):
    """Spotlight's own window over KRunner (spotlight/), and files without an indexer."""
    changed = False
    shutil.rmtree(DATA / "qml/org/kde/krunner", ignore_errors=True)
    # KRunner's results module with Spotlight behind it, seen by KRunner only
    system = Path("/usr/lib/x86_64-linux-gnu/qt6/qml/org/kde/milou")
    own = DATA / "qml-krunner/org/kde/milou"
    if system.is_dir():
        lines = [l for l in (system / "qmldir").read_text().splitlines() if not l.startswith(("prefer ", "typeinfo ", "linktarget "))]
        changed |= write(own / "qmldir", "\n".join(lines) + "\n")
        view = (system / "ResultsView.qml").read_text(encoding="utf-8").rstrip()
        door = "\n    // kali-looks: Spotlight's window in place of KRunner's\n    SpotlightDoor { list: listView }\n}\n"
        changed |= write(own / "ResultsView.qml", view[:-1].rstrip() + "\n" + door)
        changed |= write(own / "ResultDelegate.qml", (system / "ResultDelegate.qml").read_text(encoding="utf-8"))
        for f in ("Spotlight.qml", "SpotlightDoor.qml"):
            changed |= write(own / f, (HERE / "spotlight" / f).read_text(encoding="utf-8"))
        lib = own / "libmilou.so"
        if not lib.is_symlink():
            lib.symlink_to(system / "libmilou.so")
    runner = HERE / "spotlight/files-runner"
    write(HOME / ".local/share/dbus-1/services/io.github.iiciel.kalilooks.files.service",
          f"[D-BUS Service]\nName=io.github.iiciel.kalilooks.files\nExec=/usr/bin/python3 {runner}\n")
    changed |= write(DATA / "mac-names/krunner/dbusplugins/kali-looks-files.desktop", RUNNER)
    write(Path(tree) / "systemd/user/plasma-krunner.service.d/kali-looks-spotlight.conf",
          "# kali-looks: Spotlight's window instead of KRunner's\n"
          f"[Service]\nEnvironment=QML_IMPORT_PATH={DATA / 'qml-krunner'}\n")
    # Spotlight doesn't list keyboard shortcuts, and KDE's file index is off (files-runner instead)
    rc = Path(tree) / "krunnerrc"
    if rc.exists():
        cfg = KConfig(rc)
        for plugin in ("krunner_keys", "baloosearch", "helprunner"):
            if cfg.get(["Plugins"], f"{plugin}Enabled") is None:
                cfg.set(["Plugins"], f"{plugin}Enabled", "false")
        cfg.save()
    if changed:
        log("Spotlight: Tahoe's window; files, actions and the clipboard in it")


# --- Firefox's own menus in the menu bar ---------------------------------------------------
FIREFOX_PREF = 'user_pref("widget.gtk.global-menu.enabled", true); // kali-looks: File, Edit, View… in the menu bar\n'


def firefox_menus():
    """Firefox can hand its menus to the desktop's menu bar, but ships with that off."""
    for root in (HOME / ".mozilla/firefox", HOME / ".config/mozilla/firefox"):
        for prefs in root.glob("*/prefs.js"):
            user = prefs.with_name("user.js")
            text = user.read_text(encoding="utf-8") if user.exists() else ""
            if "widget.gtk.global-menu.enabled" in text:
                continue
            user.write_text(text + ("" if not text or text.endswith("\n") else "\n") + FIREFOX_PREF, encoding="utf-8")
            log(f"Firefox: its menus in the menu bar ({prefs.parent.name}), from its next start")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    tree = sys.argv[1]
    for step in (programs, lambda: dock(tree), lambda: dock_shelf(tree), dock_menus, notification_center, lambda: desktop(tree), finder_toolbar, lambda: desktop_windows(tree), lambda: settings(tree), lambda: menu_checks(tree), lambda: chevrons(tree), lambda: app_names(tree), firefox_menus, volume_display, lambda: switcher(tree), lambda: mission_control(tree), lambda: spotlight(tree), lambda: windows(tree), icons):
        try:
            step()
        except Exception as e:  # never stops the session from starting
            log(f"a step failed: {e!r}")


if __name__ == "__main__":
    main()

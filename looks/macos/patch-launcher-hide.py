#!/usr/bin/env python3
"""kali-looks: Launchpad: full app names on hover, and "Remove from Launchpad".

The Launchpad cuts long names to one line ("Cisco Packet Tr..."), so two apps that only
differ at the end look the same. Hovering a cut name now shows it whole. Right-click an
app for "Remove from Launchpad": it hides the app (NoDisplay in your own copy of its
.desktop file, through kali-looks-launchpad-hide), and the app stays installed.
Patches the Launchpad's source before it's built, or an installed copy; safe to run again.

  patch-launcher-hide.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.launcher/contents/ui"

MAIN_OLD = "    readonly property var dockButtonIcon: Plasmoid.icon\n"
MAIN_NEW = '''    // kali-looks: "Remove from Launchpad" hides an app, which stays installed
    // (kali-looks-launchpad-hide; patch-launcher-hide.py)
    P5Support.DataSource {
        id: kaliLooksExec
        engine: "executable"
        onNewData: (source, data) => disconnectSource(source)
    }
    function kaliLooksAddHide(actionMenu, url) {
        const path = decodeURIComponent(String(url || "").replace(/^file:\\/\\//, ""));
        if (!path.endsWith(".desktop")) return;
        actionMenu.actionList = (actionMenu.actionList || []).concat([
            { text: i18n("Remove from Launchpad"), icon: "edit-delete-remove",
              actionId: "_kalilooks_hide", actionArgument: path }
        ]);
    }
    function kaliLooksTrigger(actionId, argument) {
        if (actionId !== "_kalilooks_hide") return false;
        const quoted = "'" + String(argument).replace(/'/g, "'\\\\''") + "'";
        kaliLooksExec.connectSource("sh -c 'exec \\"$HOME/.local/bin/kali-looks-launchpad-hide\\" \\"$1\\"' hide " + quoted);
        return true;
    }
    readonly property var dockButtonIcon: Plasmoid.icon
'''

# (file in contents/ui, upstream text, patched text)
EDITS = [
    ('main.qml', MAIN_OLD, MAIN_NEW),
    ('AppGridViewDelegate.qml',
     '\t\tTools.fillActionMenu(i18n, actionMenu, actionList, globalFavorites, model.favoriteId);\n\t}\n'
     '\tonActionTriggered: (actionId, actionArgument) => {\n',
     '\t\tTools.fillActionMenu(i18n, actionMenu, actionList, globalFavorites, model.favoriteId);\n'
     '\t\tkicker.kaliLooksAddHide(actionMenu, model.url);\n\t}\n'
     '\tonActionTriggered: (actionId, actionArgument) => {\n'
     '\t\tif (kicker.kaliLooksTrigger(actionId, actionArgument)) return;\n'),
    ('AppGridViewDelegate.qml',
     '\t\tcursorShape: Qt.PointingHandCursor\n\t\thoverEnabled: !view.movedWithWheel\n',
     '\t\tcursorShape: Qt.PointingHandCursor\n\t\thoverEnabled: !view.movedWithWheel\n'
     '\t\t// kali-looks: a name cut short shows whole on hover\n'
     '\t\tToolTip.visible: containsMouse && appname.truncated && !gridDelegate.isDraging\n'
     '\t\tToolTip.text: appname.text\n'
     '\t\tToolTip.delay: Kirigami.Units.toolTipDelay\n'),
    ('AppListViewDelegate.qml',
     '\t\tTools.fillActionMenu(i18n, actionMenu, actionList, globalFavorites, model.favoriteId);\n\t}\n',
     '\t\tTools.fillActionMenu(i18n, actionMenu, actionList, globalFavorites, model.favoriteId);\n'
     '\t\tkicker.kaliLooksAddHide(actionMenu, model.url);\n\t}\n'),
    ('AppListViewDelegate.qml',
     '\tfunction actionTriggered(actionId, actionArgument) {\n',
     '\tfunction actionTriggered(actionId, actionArgument) {\n'
     '\t\tif (kicker.kaliLooksTrigger(actionId, actionArgument)) { root.toggle(); return; }\n'),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    texts = {}
    for rel, old, new in EDITS:
        texts.setdefault(rel, (ui / rel).read_text())
    patched = already = 0
    for rel, old, new in EDITS:
        s = texts[rel]
        if new in s:
            already += 1
        elif old in s:
            texts[rel] = s.replace(old, new, 1)
            patched += 1
        else:
            sys.exit(f"launcher hide: {rel} changed upstream; not patched")
    for rel, s in texts.items():
        f = ui / rel
        if f.read_text() != s:
            f.write_text(s)
    print(f"launcher hide: {patched} edits made, {already} already in place")


if __name__ == "__main__":
    main()

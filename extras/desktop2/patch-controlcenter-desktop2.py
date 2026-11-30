#!/usr/bin/env python3
"""desktop2: a "Desktop 2" switch in the macOS Tahoe Control Center.

Click it to open Desktop 2, click it again to close it (everything changed in it is
deleted). It only checks whether Desktop 2 is running while the Control Center is
open, so nothing runs in the background.

Patches the installed Control Center; safe to run again. Running
`looks setup macos` rebuilds the Control Center without it: run this again after.

  patch-controlcenter-desktop2.py [installed plasmoid folder]
"""
import shutil
import sys
from pathlib import Path

DEFAULT = "~/.local/share/plasma/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter"
HERE = Path(__file__).resolve().parent
MARK = "desktop2: Desktop 2 switch"

TILE = '''        // desktop2: Desktop 2 switch. Open or close the throwaway copy of this desktop.
        ControlTile {
            id: desktop2Tile
            property bool on: false
            Layout.columnSpan: 2; Layout.fillWidth: false; Layout.preferredWidth: 139; Layout.minimumWidth: 0; Layout.preferredHeight: 63; padding: 0
            contentItem: ControlAction {
                text: i18n("Desktop 2")
                symbol: Qt.resolvedUrl("symbols/mttkde-control-desktop2.svg")
                iconDisc: true
                active: desktop2Tile.on
                subtitle: desktop2Tile.on ? i18n("On") : i18n("Off")
                onClicked: {
                    view.closeRequested();
                    desktop2Cmd.connectSource("setsid -f \\"$HOME/.local/bin/desktop2\\" toggle >/dev/null 2>&1");
                }
            }
            Support.DataSource {
                id: desktop2Cmd
                engine: "executable"
                readonly property string query: "\\"$HOME/.local/bin/desktop2\\" status"
                onNewData: (source, data) => {
                    if (source === query) desktop2Tile.on = data.stdout.indexOf("is running") >= 0;
                    disconnectSource(source);
                }
            }
            // Only while the Control Center is open.
            Timer {
                interval: 1500; repeat: true; triggeredOnStart: true
                running: view.section === "" && !!desktop2Tile.Window.window && desktop2Tile.Window.window.visible
                onTriggered: desktop2Cmd.connectSource(desktop2Cmd.query)
            }
        }
'''

EDITS = [
    ("desktop2: Support import", "ControlView.qml",
     "import org.kde.plasma.private.battery as Power\n",
     "import org.kde.plasma.private.battery as Power\n"
     "import org.kde.plasma.plasma5support as Support // desktop2: Support import\n"),
    (MARK, "ControlView.qml",
     "        ControlTile {\n            id: display\n",
     TILE + "        ControlTile {\n            id: display\n"),
    ("surface(desktop2Tile)", "ControlView.qml",
     "surface(battery),",
     "surface(battery),surface(desktop2Tile),"),
]


def main():
    base = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT).expanduser()
    ui = base / "contents/ui"
    if not ui.is_dir():
        sys.exit(f"desktop2: no Control Center at {base}")
    texts = {}
    for mark, rel, old, _ in EDITS:
        s = texts.setdefault(rel, (ui / rel).read_text())
        if mark not in s and old not in s:
            sys.exit(f"desktop2: {rel} changed; Control Center not patched")
    done = []
    for mark, rel, old, new in EDITS:
        s = texts[rel]
        if mark in s:
            done.append("already")
        else:
            texts[rel] = s.replace(old, new, 1)
            done.append("patched")
    for rel, s in texts.items():
        (ui / rel).write_text(s)
    shutil.copy(HERE / "mttkde-control-desktop2.svg", ui / "symbols/mttkde-control-desktop2.svg")
    print("desktop2: Control Center switch %s" % ", ".join(done))


if __name__ == "__main__":
    main()

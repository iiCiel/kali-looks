#!/usr/bin/env python3
"""blackscreen: a "Blackout" button in the macOS Tahoe Control Center.

Click it and every screen turns pure black (OLED safe) until you click or press a key.
Nothing runs in the background until you click it.

Patches the installed Control Center; safe to run again. Running
`looks setup macos` rebuilds the Control Center without it: run this again after.

  patch-controlcenter-blackscreen.py [installed plasmoid folder]
"""
import shutil
import sys
from pathlib import Path

DEFAULT = "~/.local/share/plasma/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter"
HERE = Path(__file__).resolve().parent
MARK = "blackscreen: Black Screen button"

TILE = '''        // blackscreen: Black Screen button. Pure black on every screen until a click or key.
        ControlTile {
            id: blackscreenTile
            Layout.columnSpan: 2; Layout.fillWidth: false; Layout.preferredWidth: 139; Layout.minimumWidth: 0; Layout.preferredHeight: 63; padding: 0
            contentItem: ControlAction {
                text: i18n("Blackout")
                symbol: Qt.resolvedUrl("symbols/mttkde-control-blackscreen.svg")
                iconDisc: true
                subtitle: i18n("OLED safe")
                onClicked: {
                    view.closeRequested();
                    commands.connectSource("setsid -f \\"$HOME/.local/bin/blackscreen\\" >/dev/null 2>&1");
                }
            }
        }
'''

EDITS = [
    (MARK, "ControlView.qml",
     "        ControlTile {\n            id: display\n",
     TILE + "        ControlTile {\n            id: display\n"),
    ("surface(blackscreenTile)", "ControlView.qml",
     "surface(media),",
     "surface(blackscreenTile),surface(media),"),
]


def main():
    base = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT).expanduser()
    ui = base / "contents/ui"
    if not ui.is_dir():
        sys.exit(f"blackscreen: no Control Center at {base}")
    texts = {}
    for mark, rel, old, _ in EDITS:
        s = texts.setdefault(rel, (ui / rel).read_text())
        if mark not in s and old not in s:
            sys.exit(f"blackscreen: {rel} changed; Control Center not patched")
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
    shutil.copy(HERE / "mttkde-control-blackscreen.svg", ui / "symbols/mttkde-control-blackscreen.svg")
    print("blackscreen: Control Center button %s" % ", ".join(done))


if __name__ == "__main__":
    main()

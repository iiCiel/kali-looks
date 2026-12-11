#!/usr/bin/env python3
"""kali-looks: a "Look" button in the macOS Tahoe Control Center. It names the look that's
on (macOS Tahoe, Storybook or Adventure Tale) and opens Desktop Look (look-picker.py) to
change it; right-click or press and hold does the same.

Patches the installed Control Center (tahoe-finish.py runs this before every Tahoe
session; safe to run again). A skin keeps a copy of the Control Center's files to put
back when it's switched off: that copy gets the button too, and the skin's record of the
file is updated, so switching looks never loses it.

  patch-controlcenter-look.py [installed plasmoid folder]
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

HOME = Path.home()
DEFAULT = HOME / ".local/share/plasma/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter"
HERE = Path(__file__).resolve().parent
MARK = "kali-looks: Look button (2)"
START = "        // kali-looks: Look button"
DATA = HOME / ".local/share/kali-looks"
SKIN_STATE = DATA / "storybook.json"
SKIN_BACKUP = DATA / "storybook-qml"
REL = "org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui/ControlView.qml"

TILE = '''        // kali-looks: Look button (2). Which look dresses the Mac desktop: macOS Tahoe, Storybook
        // or another skin (looks/macos/look-picker.py). Right-click or hold: the same.
        ControlTile {
            id: lookTile
            property string current: ""
            Layout.columnSpan: 2; Layout.fillWidth: false; Layout.preferredWidth: 139; Layout.minimumWidth: 0; Layout.preferredHeight: 63; padding: 0
            contentItem: ControlAction {
                text: i18n("Look")
                symbol: Qt.resolvedUrl("symbols/mttkde-control-look.svg")
                iconDisc: true
                subtitle: ({tahoe: i18n("macOS Tahoe"), storybook: i18n("Storybook"), adventure: i18n("Adventure Tale"),
                            seasons: i18n("Seasons"), quest: i18n("Pixel Quest")})[lookTile.current] || i18n("Change the look")
                settingsPage: "$HOME/.local/bin/kali-looks-look-picker"
                onClicked: {
                    view.closeRequested();
                    commands.connectSource("setsid -f \\"$HOME/.local/bin/kali-looks-look-picker\\" >/dev/null 2>&1");
                }
            }
            Support.DataSource {
                id: lookCmd
                engine: "executable"
                readonly property string query: "cat \\"$HOME/.local/share/kali-looks/skin\\" 2>/dev/null || ([ -e \\"$HOME/.local/share/kali-looks/storybook-off\\" ] && echo tahoe || echo storybook)"
                onNewData: (source, data) => {
                    if (source === query) lookTile.current = data.stdout.trim();
                    disconnectSource(source);
                }
            }
            // Only while the Control Center is open.
            Timer {
                interval: 3000; repeat: true; triggeredOnStart: true
                running: view.section === "" && !!lookTile.Window.window && lookTile.Window.window.visible
                onTriggered: lookCmd.connectSource(lookCmd.query)
            }
        }
'''
SUPPORT_IMPORT = "import org.kde.plasma.plasma5support as Support"


def patch(text):
    """The button added to one copy of ControlView.qml (None: it changed too much)."""
    if MARK in text:
        return text
    anchor = "        ControlTile {\n            id: display\n"
    if START in text and anchor in text:        # an older Look button: this one instead
        s, e = text.index(START), text.index(anchor)
        if s < e:
            return text[:s] + TILE + text[e:]
    if anchor not in text or "surface(media)," not in text:
        return None
    text = text.replace(anchor, TILE + anchor, 1)
    text = text.replace("surface(media),", "surface(lookTile),surface(media),", 1)
    if SUPPORT_IMPORT not in text:
        first = text.index("\nimport ") + 1
        text = text[:first] + SUPPORT_IMPORT + " // kali-looks: Look button\n" + text[first:]
    return text


def main():
    base = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else DEFAULT
    ui = base / "contents/ui"
    view = ui / "ControlView.qml"
    if not view.is_file():
        sys.exit(f"look button: no Control Center at {base}")
    old = view.read_text()
    new = patch(old)
    if new is None:
        sys.exit("look button: ControlView.qml changed; Control Center not patched")
    (ui / "symbols").mkdir(exist_ok=True)
    shutil.copy(HERE / "controlcenter/mttkde-control-look.svg", ui / "symbols/mttkde-control-look.svg")
    if new == old:
        print("look button: already there")
        return
    view.write_text(new)
    # a skin's saved copy (what it puts back) and its record of the file
    if base.resolve() == DEFAULT.resolve():
        back = SKIN_BACKUP / REL
        if back.is_file():
            b = patch(back.read_text())
            if b:
                back.write_text(b)
        try:
            st = json.loads(SKIN_STATE.read_text())
            if REL in st.get("qml", {}):
                st["qml"][REL] = hashlib.sha1(new.encode()).hexdigest()
                SKIN_STATE.write_text(json.dumps(st, indent=1))
        except (OSError, ValueError):
            pass
    print("look button: added (shows after Plasma restarts)")


if __name__ == "__main__":
    main()

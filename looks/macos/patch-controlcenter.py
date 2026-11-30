#!/usr/bin/env python3
"""kali-looks: Control Center as on a Mac.

* Opens the moment the button is pressed, like every menu bar item on a Mac. The
  Tahoe Shell waited for the release, so the panel showed up a beat late.
* A Night Shift switch in the Display panel (click "Display"), as in macOS Tahoe.
  It turns KDE's Night Light on (all the time) or off, the same setting System
  Settings > Night Light uses.

Patches the Control Center's source before it's built, or the installed copy; safe
to run again.

  patch-controlcenter.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"

NIGHT_SHIFT = '''    // kali-looks: Night Shift, as in macOS Tahoe's Display panel (KDE's Night Light)
    MacSwitchHeader {
        id: nightShift
        Layout.fillWidth: true
        text: i18n("Night Shift")
        contentItem: ControlLabel { text: nightShift.text; verticalAlignment: Text.AlignVCenter; rightPadding: 60 }
        onToggled: nightLight.set(checked)
    }
    Support.DataSource {
        id: nightLight
        engine: "executable"
        readonly property string query: "kreadconfig6 --file kwinrc --group NightColor --key Active --default false"
        readonly property string write: "kwriteconfig6 --notify --file kwinrc --group NightColor "
        function set(on) {
            connectSource(on ? write + "--key Mode Constant && " + write + "--key Active true"
                             : write + "--key Active false");
        }
        onNewData: (source, data) => {
            if (source === query) nightShift.checked = data.stdout.trim() === "true";
            disconnectSource(source);
        }
        Component.onCompleted: connectSource(query)
    }
'''

EDITS = [
    # A Mac opens menu bar items on press, not on release.
    ("kali-looks: open on press", "PanelButton.qml",
     "        hoverEnabled: true\n        onClicked: button.clicked()\n",
     "        hoverEnabled: true\n"
     "        // kali-looks: open on press, as on a Mac (not on release)\n"
     "        onPressed: button.clicked()\n"),
    # A press on the button while the panel is open can close it twice over: the
    # panel hides as it loses focus, then the press would open it again.
    ("kali-looks: press closes", "main.qml",
     "        function toggle() { visible = !visible; }\n",
     "        // kali-looks: press closes: the panel may already have hidden as the press took focus\n"
     "        property real hiddenAt: 0\n"
     "        function toggle() { if (!visible && Date.now() - hiddenAt < 300) return; visible = !visible; }\n"),
    ("kali-looks: press closes (time)", "main.qml",
     "        onVisibleChanged: { if (visible) { requestActivate(); controls.forceActiveFocus(); } else controls.section = \"\"; }\n",
     "        // kali-looks: press closes (time)\n"
     "        onVisibleChanged: { if (visible) { requestActivate(); controls.forceActiveFocus(); } else { controls.section = \"\"; hiddenAt = Date.now(); } }\n"),
    ("kali-looks: Night Shift import", "DisplayDetails.qml",
     "import QtQuick.Layouts\n",
     "import QtQuick\nimport QtQuick.Layouts\nimport org.kde.plasma.plasma5support as Support // kali-looks: Night Shift import\n"),
    ("kali-looks: Night Shift, as in", "DisplayDetails.qml",
     "    DisplayView { Layout.fillWidth: true; detailed: true }\n",
     "    DisplayView { Layout.fillWidth: true; detailed: true }\n" + NIGHT_SHIFT),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    # check everything first so a changed upstream file never leaves half a patch
    texts = {}
    for mark, rel, old, _ in EDITS:
        s = texts.setdefault(rel, (ui / rel).read_text())
        if mark not in s and old not in s:
            sys.exit(f"control center: {rel} changed upstream; not patched")
    results = []
    for mark, rel, old, new in EDITS:
        s = texts[rel]
        if mark in s:
            results.append("already")
        else:
            texts[rel] = s.replace(old, new, 1)
            results.append("patched")
    for rel, s in texts.items():
        (ui / rel).write_text(s)
    print("control center: open on press %s, press closes %s/%s, Night Shift %s/%s" % tuple(results))


if __name__ == "__main__":
    main()

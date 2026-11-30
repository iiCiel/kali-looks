#!/usr/bin/env python3
"""kali-looks: right-click or press and hold a Control Center control to open its settings.

  Wi-Fi -> Network settings        Bluetooth -> Bluetooth settings
  Screen Mirroring -> Display      Appearance (dark mode) -> Colors
  Screenshot -> Spectacle          Focus -> Notifications
  Battery -> Power settings        Overview -> Desktop effects
  Display, Sound (right-click)     Night Shift (in Display) -> Night Light

Run after patch-controlcenter.py (it adds Night Shift). Patches the Control Center's
source before it's built, or the installed copy; safe to run again.

  patch-controlcenter-settings.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"
OPEN = 'setsid -f systemsettings {0} >/dev/null 2>&1'

ACTION_SETTINGS = '''    signal discClicked()
    // kali-looks: settings on right-click or press and hold ("systemsettings <kcm>" or a command)
    property string settingsPage: ""
    onPressAndHold: if (settingsPage) settingsRunner.open()
    Support.DataSource {
        id: settingsRunner
        engine: "executable"
        function open() {
            connectSource("setsid -f " + (action.settingsPage.indexOf("kcm_") === 0 ? "systemsettings " : "")
                          + action.settingsPage + " >/dev/null 2>&1");
        }
        onNewData: (source, data) => disconnectSource(source)
    }
    MouseArea {
        anchors.fill: parent; z: 10
        acceptedButtons: Qt.RightButton
        enabled: action.settingsPage !== ""
        onClicked: settingsRunner.open()
    }
'''


def right_click(tile, kcm):
    return ('            // kali-looks: settings on right-click\n'
            f'            MouseArea {{ parent: {tile}; anchors.fill: parent; z: 10; acceptedButtons: Qt.RightButton; '
            f'onClicked: commands.connectSource("{OPEN.format(kcm)}") }}\n')


# (mark, file, old, new, optional)
EDITS = [
    ("kali-looks: settings import", "ControlAction.qml",
     "import QtQuick.Controls as QQC\n",
     "import QtQuick.Controls as QQC\nimport org.kde.plasma.plasma5support as Support // kali-looks: settings import\n", False),
    ("kali-looks: settings on right-click or press", "ControlAction.qml",
     "    signal discClicked()\n", ACTION_SETTINGS, False),
    ('settingsPage: "kcm_networkmanagement"', "ControlView.qml",
     '                onClicked: view.section = "WifiView.qml"\n',
     '                onClicked: view.section = "WifiView.qml"\n                settingsPage: "kcm_networkmanagement"\n', False),
    ('settingsPage: "kcm_bluetooth"', "ControlView.qml",
     '                disclosure: true\n                onClicked: view.section = "BluetoothView.qml"\n',
     '                disclosure: true\n                onClicked: view.section = "BluetoothView.qml"\n                settingsPage: "kcm_bluetooth"\n', False),
    ('settingsPage: "kcm_kwin_effects"', "ControlView.qml",
     'contentItem: ControlAction { text: i18n("Overview");',
     'contentItem: ControlAction { settingsPage: "kcm_kwin_effects"; text: i18n("Overview");', False),
    ('settingsPage: "kcm_kscreen"; text: i18n("Screen Mirroring")', "ControlView.qml",
     'contentItem: ControlAction { text: i18n("Screen Mirroring");',
     'contentItem: ControlAction { settingsPage: "kcm_kscreen"; text: i18n("Screen Mirroring");', False),
    ('settingsPage: "kcm_colors"', "ControlView.qml",
     '                onClicked: commands.run(mode === "light" ? "dark" : mode === "dark" ? "auto" : "light")\n',
     '                onClicked: commands.run(mode === "light" ? "dark" : mode === "dark" ? "auto" : "light")\n                settingsPage: "kcm_colors"\n', False),
    ('settingsPage: "spectacle --launchonly"', "ControlView.qml",
     'contentItem: ControlAction { text: i18n("Screenshot");',
     'contentItem: ControlAction { settingsPage: "spectacle --launchonly"; text: i18n("Screenshot");', False),
    ('FocusSwitch { settingsPage:', "ControlView.qml",
     "contentItem: FocusSwitch {}",
     'contentItem: FocusSwitch { settingsPage: "kcm_notifications" }', False),
    ('settingsPage: "kcm_powerdevilprofilesconfig"', "ControlView.qml",
     'contentItem: ControlAction { text: i18n("Battery");',
     'contentItem: ControlAction { settingsPage: "kcm_powerdevilprofilesconfig"; text: i18n("Battery");', False),
    ("MouseArea { parent: display;", "ControlView.qml",
     '            contentItem: DisplayView { onDetailsRequested: view.section = "DisplayDetails.qml" }\n',
     '            contentItem: DisplayView { onDetailsRequested: view.section = "DisplayDetails.qml" }\n'
     + right_click("display", "kcm_kscreen"), False),
    ("MouseArea { parent: audio;", "ControlView.qml",
     '            contentItem: AudioView { onDetailsRequested: view.section = "AudioDetails.qml" }\n',
     '            contentItem: AudioView { onDetailsRequested: view.section = "AudioDetails.qml" }\n'
     + right_click("audio", "kcm_pulseaudio"), False),
    ("kali-looks: Night Shift settings", "DisplayDetails.qml",
     "        onToggled: nightLight.set(checked)\n",
     "        onToggled: nightLight.set(checked)\n"
     "        // kali-looks: Night Shift settings on right-click or press and hold\n"
     f"        onPressAndHold: nightLight.connectSource(\"{OPEN.format('kcm_nightlight')}\")\n"
     "        MouseArea { anchors.fill: parent; acceptedButtons: Qt.RightButton; "
     f"onClicked: nightLight.connectSource(\"{OPEN.format('kcm_nightlight')}\") }}\n", True),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    texts = {}
    for mark, rel, old, _, optional in EDITS:
        s = texts.setdefault(rel, (ui / rel).read_text())
        if mark not in s and old not in s and not optional:
            sys.exit(f"control center settings: {rel} changed upstream; not patched")
    done = {"patched": 0, "already": 0, "skipped": 0}
    for mark, rel, old, new, optional in EDITS:
        s = texts[rel]
        if mark in s:
            done["already"] += 1
        elif old in s:
            texts[rel] = s.replace(old, new, 1)
            done["patched"] += 1
        else:
            done["skipped"] += 1
    for rel, s in texts.items():
        (ui / rel).write_text(s)
    print("control center settings: %(patched)d patched, %(already)d already, %(skipped)d skipped" % done)


if __name__ == "__main__":
    main()

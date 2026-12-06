#!/usr/bin/env python3
"""kali-looks: battery percentage in the menu bar, as on a Mac.

macOS can show the charge next to the battery icon ("87%" to its left; Control Center
> Battery > Show Percentage). The Tahoe Shell's battery button only had the icon.

* The menu bar button (PanelButton.qml, shared by every Tahoe menu bar icon) gets an
  optional `text`, drawn left of the icon in the clock's font and the menu bar's ink;
  the hover capsule widens to cover both. Buttons without text are unchanged.
* The battery button sets that text to the charge ("87%"), nothing when there is no
  battery.

Patches the Tahoe source before it's built, or the installed plasmoids; safe to run again.

  patch-battery-percent.py <macos-tahoe source tree | installed plasmoids folder>
"""
import sys
from pathlib import Path

SRC = "src/offline/plasmoids"
CC = "org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui/PanelButton.qml"
BATTERY = "org.kde.mac-tahoe-liquid-kde.battery/contents/ui/main.qml"

EDITS = [
    ("kali-looks: text left of the icon", CC,
     "    property real iconSize: 16\n    implicitWidth: Style.panelButtonWidth\n",
     "    property real iconSize: 16\n"
     "    // kali-looks: text left of the icon (the battery's \"87%\"), as on a Mac\n"
     "    property string text: \"\"\n"
     "    implicitWidth: text ? Style.panelButtonWidth + textItem.implicitWidth + 4 : Style.panelButtonWidth\n"),
    ("kali-looks: height stays square", CC,
     "    implicitHeight: implicitWidth\n",
     "    implicitHeight: Style.panelButtonWidth // kali-looks: height stays square with text\n"),
    ("kali-looks: the text, in the menu bar clock's font", CC,
     "    Kirigami.Icon {\n        anchors.centerIn: parent\n",
     "    // kali-looks: the text, in the menu bar clock's font\n"
     "    Text {\n"
     "        id: textItem\n"
     "        visible: button.text !== \"\"\n"
     "        text: button.text\n"
     "        anchors.left: parent.left\n"
     "        anchors.leftMargin: (Style.panelButtonWidth - button.iconSize) / 2\n"
     "        anchors.verticalCenter: parent.verticalCenter\n"
     "        color: ink.foreground\n"
     "        font.family: \"SF Pro Text\"\n"
     "        font.pointSize: 10\n"
     "        font.weight: Font.Medium\n"
     "    }\n"
     "    Kirigami.Icon {\n"
     "        anchors.centerIn: button.text ? undefined : parent\n"
     "        anchors.right: button.text ? parent.right : undefined\n"
     "        anchors.rightMargin: (Style.panelButtonWidth - width) / 2\n"
     "        anchors.verticalCenter: button.text ? parent.verticalCenter : undefined\n"),
    ("kali-looks: battery percentage", BATTERY,
     "        selected: popup.visible\n",
     "        // kali-looks: battery percentage next to the icon, as on a Mac\n"
     "        text: power.hasInternalBatteries ? power.percent + \"%\" : \"\"\n"
     "        selected: popup.visible\n"),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    root = base / SRC if (base / SRC).is_dir() else base
    texts = {}
    for mark, rel, old, _ in EDITS:
        s = texts.setdefault(rel, (root / rel).read_text())
        if mark not in s and old not in s:
            sys.exit(f"battery percentage: {rel} changed upstream; not patched")
    results = []
    for mark, rel, old, new in EDITS:
        if mark in texts[rel]:
            results.append("already")
        else:
            texts[rel] = texts[rel].replace(old, new, 1)
            results.append("patched")
    for rel, s in texts.items():
        (root / rel).write_text(s)
    print("battery percentage: menu bar text %s/%s/%s, battery %s" % tuple(results))


if __name__ == "__main__":
    main()

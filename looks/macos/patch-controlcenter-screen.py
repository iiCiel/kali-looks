#!/usr/bin/env python3
"""kali-looks: Control Center always opens under the menu bar it was clicked on.

Plasma flips a top-edge popup above its panel when it doesn't fit below it.
On a shorter screen (the 900 px laptop screen next to a 1080 px monitor, with
the Dock reserving the bottom) the Control Center's 831 px window, shadow
margin included, doesn't fit, so it opened above the menu bar, off the screen,
and looked like it never opened. After it is shown, it is moved back under the
menu bar it belongs to. Patches the Control Center's source before it's built,
or an installed copy; safe to run again.

  patch-controlcenter-screen.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"
MARK = "// kali-looks: keep on screen"
OLD = "onVisibleChanged: { if (visible) { requestActivate(); controls.forceActiveFocus(); }"
NEW = "onVisibleChanged: { if (visible) { requestActivate(); controls.forceActiveFocus(); Qt.callLater(keepOnScreen); }"
FUNC = ("        " + MARK + ": Plasma flips it above the menu bar when the screen is short\n"
        "        function keepOnScreen() { const top = root.mapToGlobal(0, root.height).y;"
        " if (visible && y < top - 40) y = top - 5; }\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    f = ui / "main.qml"
    text = f.read_text()
    if MARK in text:
        print("Control Center already keeps itself on screen")
        return
    if OLD not in text:
        sys.exit(f"patch-controlcenter-screen: expected code not found in {f}")
    text = text.replace(OLD, NEW, 1)
    anchor = "        // kali-looks: press closes (time)\n"
    if anchor not in text:
        sys.exit(f"patch-controlcenter-screen: anchor not found in {f}")
    text = text.replace(anchor, FUNC + anchor, 1)
    f.write_text(text)
    print("Control Center now stays under the menu bar it was opened from")


if __name__ == "__main__":
    main()

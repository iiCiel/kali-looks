#!/usr/bin/env python3
"""kali-looks: the Dock under the pointer, as on a Mac.

On a Mac (magnification off, the default) pointing at a Dock icon only shows the
app's name above it. The Tahoe Shell also draws the icon in KDE's "active" state,
which washes it out, and gives open apps KDE's tooltip (window title and a close
button). This keeps the icons unchanged and shows just the name, open or not, playing media
or not, the moment the pointer reaches the icon (Plasma waits 0.7 s) (the
size stays as set by dockMagnification, which tahoe-finish sets to 100). Patches the
task manager's source before it's built; safe to run again.

  patch-dock-hover.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

UI = ""   # file names below are relative to the plasmoid's contents/ui
SRC_UI = "src/offline/plasmoids/org.kde.mac.tahoe.liquid.taskmanager/contents/ui"

EDITS = [
    ("kali-looks: no hover wash", UI + "Task.qml",
     "            anchors.fill: parent\n\n            active: task.highlighted\n            enabled: true\n",
     "            anchors.fill: parent\n\n            // kali-looks: no hover wash: a Mac shows the name, the icon itself doesn't change\n"
     "            active: false\n            enabled: true\n"),
    ("kali-looks: name only", UI + "ToolTipDelegate.qml",
     "    sourceComponent: isLauncher && parentTask?.tasksRoot.iconsOnly && !playerData\n"
     "        ? dockLauncherLabel : isGroup ? groupToolTip : singleTooltip\n",
     "    // kali-looks: name only, open or not, as on a Mac\n"
     "    sourceComponent: parentTask?.tasksRoot.iconsOnly && !playerData\n"
     "        ? dockLauncherLabel : isGroup ? groupToolTip : singleTooltip\n"),
    # A Mac shows the name the moment the pointer reaches an icon; Plasma waits 0.7 s,
    # so moving along the Dock showed nothing at all.
    ("kali-looks: name at once", UI + "Task.qml",
     "        if (containsMouse) {\n"
     "            task.forceActiveFocus(Qt.MouseFocusReason);\n"
     "            task.updateMainItemBindings();\n",
     "        if (containsMouse) {\n"
     "            task.forceActiveFocus(Qt.MouseFocusReason);\n"
     "            task.updateMainItemBindings();\n"
     "            // kali-looks: name at once, as on a Mac (Plasma waits 0.7 s). Again a moment\n"
     "            // later, for an icon whose label is still loading (running apps' icons)\n"
     "            if (!task.inPopup && task.active) {\n"
     "                task.showToolTip();\n"
     "                Qt.callLater(() => { if (task.containsMouse && task.active) task.showToolTip(); });\n"
     "            }\n"),
    # Playing media (Firefox, mpv) got KDE's media-player card instead of the name.
    ("kali-looks: name even when playing", UI + "ToolTipDelegate.qml",
     "    sourceComponent: parentTask?.tasksRoot.iconsOnly && !playerData\n",
     "    // kali-looks: name even when playing media (a Mac shows no player card)\n"
     "    sourceComponent: parentTask?.tasksRoot.iconsOnly\n"),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    # the installed copy is what the Dock runs (~/.local/share/plasma/plasmoids/...)
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    results = []
    for mark, rel, old, new in EDITS:
        f = ui / rel
        s = f.read_text()
        if mark in s:
            results.append("already")
        elif old in s:
            f.write_text(s.replace(old, new, 1))
            results.append("patched")
        else:
            sys.exit(f"dock hover: {Path(rel).name} changed upstream; not patched")
    print("dock hover: icon %s, name %s, name at once %s, name when playing %s" % tuple(results))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""kali-looks: Dock magnification as on a Mac.

With Magnification on (System Settings > Desktop & Dock on a Mac), the icon under the
pointer grows up from the Dock's floor, and its neighbours grow a little less the
further they are, moving apart so none overlap; the effect follows the pointer as it
slides along the Dock. The Tahoe Shell only scaled the one icon under the pointer,
from its centre, over its neighbours. This tracks the pointer across the task list
and gives each icon a scale that falls off with its distance (a cosine bell about
2.6 icons wide each way) and a shift that keeps them apart. The size comes from the
Dock's dockMagnification setting (100 = off). Patches the task manager's source
before it's built (its QML is built into the plugin); safe to run again.

  patch-dock-magnify.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac.tahoe.liquid.taskmanager/contents/ui"
MARK = "kali-looks: Mac magnification"

EDITS = [
    ("Task.qml",
     '''    readonly property bool dockMagnified: !inPopup && !tasksRoot.vertical && containsMouse
    readonly property real configuredDockScale: Math.max(
        1.0, Math.min(1.5, Number(Plasmoid.configuration.dockMagnification) / 100.0))
    readonly property real reducedDockScale: 1.0 + (configuredDockScale - 1.0) * 0.9
    readonly property real dockScale: dockMagnified ? reducedDockScale : 1.0

    // Transform the complete delegate so badges, audio/mute controls, progress,
    // and group indicators stay attached to the icon during magnification.
    // Layout geometry remains unchanged, so neighbouring tasks do not jump.
    z: dockMagnified ? 10 : 0
    scale: dockScale
    transformOrigin: Item.Center
    Behavior on scale {
        NumberAnimation { duration: 140; easing.type: Easing.OutCubic }
    }
''',
     '''    // ''' + MARK + ''': the icons near the pointer grow up from the Dock's
    // floor, less the further they are, and move apart so none overlap.
    readonly property real configuredDockScale: Math.max(
        1.0, Math.min(1.5, Number(Plasmoid.configuration.dockMagnification) / 100.0))
    readonly property real dockSpread: 2.6
    function dockFalloffAt(item: Item): real {
        const px = tasksRoot.dockPointerX;
        if (px < 0 || !item || !item.visible || item.width <= 0) {
            return 0;
        }
        const d = Math.abs(item.x + item.width / 2 - px) / item.width;
        return d >= dockSpread ? 0 : (1 + Math.cos(Math.PI * d / dockSpread)) / 2;
    }
    readonly property real dockFalloff: inPopup || tasksRoot.vertical ? 0 : dockFalloffAt(task)
    readonly property real dockScale: 1.0 + (configuredDockScale - 1.0) * dockFalloff
    readonly property bool dockMagnified: dockScale > 1.001
    // Half of the growth of every icon to the left pushes this one right, half of
    // every icon's to the right pushes it left: each keeps its gap.
    readonly property real dockShift: {
        if (inPopup || tasksRoot.vertical || tasksRoot.dockPointerX < 0 || configuredDockScale <= 1.0) {
            return 0;
        }
        let left = 0, right = 0;
        for (const other of (parent ? parent.children : [])) {
            if (other === task || other.dockScale === undefined || !other.visible) {
                continue;
            }
            const grow = (1.0 + (configuredDockScale - 1.0) * dockFalloffAt(other)) - 1.0;
            if (other.x < x) {
                left += grow * other.width;
            } else {
                right += grow * other.width;
            }
        }
        return (left - right) / 2;
    }

    // Transform the complete delegate so badges, audio/mute controls, progress,
    // and group indicators stay attached to the icon during magnification.
    // Layout geometry remains unchanged; the shift keeps neighbours apart.
    z: dockMagnified ? 10 * dockScale : 0
    // grows from the icon's own bottom edge (the Dock's floor): the dot stays put
    property real dockScaleShown: dockScale
    Behavior on dockScaleShown {
        enabled: tasksRoot.dockPointerEdge
        NumberAnimation { duration: 120; easing.type: Easing.OutCubic }
    }
    HoverHandler {
        id: dockHover
        enabled: !task.inPopup && task.tasksRoot.iconsOnly && !task.tasksRoot.vertical
        // covers the gap to the next icon too: no dead spot between two icons
        margin: (task.parent?.columnSpacing ?? 0) / 2 + 2
        // in the list's coordinates, which this icon's own growth doesn't change
        readonly property real listX: hovered && task.parent
            ? task.parent.mapFromItem(null, point.scenePosition.x, point.scenePosition.y).x : -1
        onListXChanged: {
            if (listX >= 0) {
                task.tasksRoot.setDockPointer(listX);
            } else {
                task.tasksRoot.leaveDockPointer();
            }
        }
    }
'''),
    ("Task.qml",
     '''    transform: Translate {
        id: translateTransform
    }
''',
     '''    transform: [
        // ''' + MARK + ''': growth from the icon's bottom edge
        Scale {
            origin.x: task.width / 2
            origin.y: iconBox.y + iconBox.height
            xScale: task.dockScaleShown
            yScale: task.dockScaleShown
        },
        Translate {
            id: translateTransform
        },
        // ''' + MARK + ''': neighbours move apart
        Translate {
            x: task.dockShift
            Behavior on x {
                enabled: task.tasksRoot.dockPointerEdge
                NumberAnimation { duration: 120; easing.type: Easing.OutCubic }
            }
        }
    ]
'''),
    ("main.qml",
     '''            TaskList {
                id: taskList
''',
     '''            TaskList {
                id: taskList

                // ''' + MARK + ''': the pointer leaving the Dock (not just
                // passing from one icon to the next)
                Timer {
                    id: dockPointerLeaveTimer
                    // long enough to cross the gap between two icons
                    interval: 350
                    onTriggered: tasks.setDockPointer(-1)
                }
                Timer {
                    id: dockPointerEdgeTimer
                    interval: 140
                    onTriggered: tasks.dockPointerEdge = false
                }
'''),
    ("main.qml",
     '''    readonly property bool iconsOnly: Plasmoid.pluginName === "org.kde.mac.tahoe.liquid.icontasks"
''',
     '''    readonly property bool iconsOnly: Plasmoid.pluginName === "org.kde.mac.tahoe.liquid.icontasks"
    // ''' + MARK + ''': pointer position along the task list (-1: not on it); the
    // growth animates only as the pointer comes onto or leaves the Dock, and
    // follows it at once while it moves along.
    property real dockPointerX: -1
    property bool dockPointerEdge: false
    function setDockPointer(x: real): void {
        if (x >= 0) {
            dockPointerLeaveTimer.stop();
        }
        if ((x < 0) !== (dockPointerX < 0)) {
            // coming onto the Dock or leaving it: grow or shrink smoothly
            dockPointerEdge = true;
            dockPointerEdgeTimer.restart();
        }
        dockPointerX = x;
    }
    function leaveDockPointer(): void {
        dockPointerLeaveTimer.restart();
    }
'''),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    files = {name: (ui / name).read_text() for name in {e[0] for e in EDITS}}
    if all(MARK in t for t in files.values()):
        print("dock magnification: already patched")
        return
    for name, old, new in EDITS:
        if files[name].count(old) != 1:
            sys.exit(f"dock magnification: {name} changed upstream; not patched")
        files[name] = files[name].replace(old, new, 1)
    for name, text in files.items():
        (ui / name).write_text(text)
    print("dock magnification: patched (Mac-style, from the Dock's floor, neighbours apart)")


if __name__ == "__main__":
    main()

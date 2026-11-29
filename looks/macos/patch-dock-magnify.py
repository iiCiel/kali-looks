#!/usr/bin/env python3
"""kali-looks: Dock magnification as on a Mac, across the whole Dock.

With Magnification on (System Settings > Desktop & Dock on a Mac), the icon under the
pointer grows up from the Dock's floor, and its neighbours grow a little less the
further they are, moving apart so none overlap; the effect follows the pointer as it
slides along the Dock, over every item (apps, recent apps, Downloads, Trash). The
Tahoe Shell only scaled the one app icon under the pointer, from its centre, over
its neighbours.

The task manager runs it for the whole Dock: it keeps where the pointer is (in the
Dock window's coordinates) and the other Dock items (recent apps, Downloads, Trash:
see DOCK_LABELS in tahoe-finish.py) register their icons with it, so every icon's
size (a cosine bell about 2.6 icons wide each way) and shift (half of the growth of
everything to its left pushes it right, half of everything to its right pushes it
left) come from the same pointer. The size comes from the Dock's dockMagnification
setting (100 = off). Patches the task manager's source before it's built (its QML is
built into the plugin); safe to run again.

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
     '''    // ''' + MARK + ''': the Dock (main.qml) works out each icon's size and
    // shift from the pointer; this icon grows up from its own bottom edge.
    readonly property bool dockInDock: !inPopup && !tasksRoot.vertical
    readonly property real dockScale: dockInDock ? 1.0 + tasksRoot.dockGrowthOf(task) : 1.0
    readonly property real dockShift: dockInDock ? tasksRoot.dockShiftOf(task) : 0
    readonly property bool dockMagnified: dockScale > 1.001
    property real dockScaleShown: dockScale
    Behavior on dockScaleShown {
        enabled: tasksRoot.dockPointerEdge
        NumberAnimation { duration: 120; easing.type: Easing.OutCubic }
    }

    // Transform the complete delegate so badges, audio/mute controls, progress,
    // and group indicators stay attached to the icon during magnification.
    // Layout geometry remains unchanged; the shift keeps neighbours apart.
    z: dockMagnified ? 10 * dockScale : 0
    HoverHandler {
        id: dockHover
        enabled: task.dockInDock && task.tasksRoot.iconsOnly
        // covers the gap to the next icon too: no dead spot between two icons
        margin: (task.parent?.columnSpacing ?? 0) / 2 + 2
        readonly property real sceneX: hovered ? point.scenePosition.x : -1
        onSceneXChanged: {
            if (sceneX >= 0) {
                task.tasksRoot.setDockPointer(sceneX);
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
        // ''' + MARK + ''': growth from the icon's bottom edge, then the shift
        Scale {
            origin.x: task.width / 2
            origin.y: iconBox.y + iconBox.height
            xScale: task.dockScaleShown
            yScale: task.dockScaleShown
        },
        Translate {
            id: translateTransform
        },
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
                // passing from one item to the next)
                Timer {
                    id: dockPointerLeaveTimer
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

    // ''' + MARK + ''' for the whole Dock. dockPointerX: where the pointer is,
    // in the Dock window's coordinates (-1: not on the Dock). Other Dock items
    // (recent apps, Downloads, Trash) register their icons and report the pointer.
    readonly property real dockMagnification: Math.max(
        1.0, Math.min(1.5, Number(Plasmoid.configuration.dockMagnification) / 100.0))
    readonly property real dockSpread: 2.6
    property real dockPointerX: -1
    property bool dockPointerEdge: false
    property var dockIcons: []
    function registerDockIcon(item: Item): void {
        if (dockIcons.indexOf(item) < 0) {
            dockIcons = dockIcons.concat([item]);
        }
    }
    function unregisterDockIcon(item: Item): void {
        dockIcons = dockIcons.filter(i => i !== item);
    }
    function setDockPointer(x: real): void {
        if (x >= 0) {
            dockPointerLeaveTimer.stop();
        }
        if ((x < 0) !== (dockPointerX < 0)) {
            // coming onto the Dock or leaving it: grow or shrink smoothly;
            // while it moves along, the icons follow it at once
            dockPointerEdge = true;
            dockPointerEdgeTimer.restart();
        }
        dockPointerX = x;
    }
    function leaveDockPointer(): void {
        dockPointerLeaveTimer.restart();
    }
    // centre of an icon in the Dock window, without its own magnification shift
    function dockCentreOf(item: Item): real {
        const p = item ? item.parent : null;
        return p ? p.mapToItem(null, item.x + item.width / 2, 0).x : -1;
    }
    function dockGrowthOf(item: Item): real {
        if (!iconsOnly || dockPointerX < 0 || dockMagnification <= 1.0 || !item || !item.visible || item.width <= 0) {
            return 0;
        }
        const d = Math.abs(dockCentreOf(item) - dockPointerX) / item.width;
        return d >= dockSpread ? 0 : (dockMagnification - 1.0) * (1 + Math.cos(Math.PI * d / dockSpread)) / 2;
    }
    function dockShiftOf(item: Item): real {
        if (dockPointerX < 0 || dockMagnification <= 1.0) {
            return 0;
        }
        const all = dockIcons.slice();
        for (let i = 0; i < taskRepeater.count; ++i) {
            all.push(taskRepeater.itemAt(i));
        }
        const centre = dockCentreOf(item);
        let left = 0, right = 0;
        for (const other of all) {
            if (!other || other === item) {
                continue;
            }
            const grow = dockGrowthOf(other) * other.width;
            if (dockCentreOf(other) < centre) {
                left += grow;
            } else {
                right += grow;
            }
        }
        return (left - right) / 2;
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
    print("dock magnification: patched (Mac-style, whole Dock, from the floor, neighbours apart)")


if __name__ == "__main__":
    main()

// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: minimized windows in the Dock, as on a Mac. Each minimized window gets its
// own Dock item between the Downloads stack and the Trash: a picture of the window with
// its app's icon in the corner. Newest next to the Trash. Click one to bring it back,
// point at one to see its title. The app's own icon keeps its place and its dot.
// The pictures come from looks/macos/dock-shots (a user service of the Tahoe session),
// which keeps a recent picture of each window: on X11 a minimized window has none left.
// Without one yet (a window minimized before the session), the app's icon shows instead.
pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import QtCore

import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.extras as PlasmaExtras
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.mac.tahoe.launcher as NativeLauncher

PlasmoidItem {
    id: root

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    Plasmoid.constraintHints: Plasmoid.CanFillArea
    preferredRepresentation: fullRepresentation

    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool inPanel: Plasmoid.location === PlasmaCore.Types.TopEdge
        || Plasmoid.location === PlasmaCore.Types.RightEdge
        || Plasmoid.location === PlasmaCore.Types.BottomEdge
        || Plasmoid.location === PlasmaCore.Types.LeftEdge

    // window ids, oldest minimized first (the newest sits next to the Trash)
    property var order: []
    // window id -> its row in the tasks model (title, icon, index)
    property var rows: ({})
    // window id -> picture version (Date.now() of the last good picture)
    property var revs: ({})

    readonly property string cacheDir: decodeURIComponent(StandardPaths.writableLocation(
        StandardPaths.GenericCacheLocation).toString().replace("file://", "")) + "/kali-looks/minimized"
    function picture(wid: string): string { return cacheDir + "/" + wid + ".png"; }

    // Same cell size as the apps, Downloads and Trash (one cell per minimized window).
    NativeLauncher.DockCell {
        id: dockCell
        applet: root
        active: root.order.length > 0 && (Plasmoid.formFactor === PlasmaCore.Types.Horizontal
            || Plasmoid.formFactor === PlasmaCore.Types.Vertical)
        vertical: root.vertical
        count: Math.max(1, root.order.length)
    }
    readonly property int n: root.order.length
    Layout.fillWidth: !vertical && n > 0
    Layout.fillHeight: vertical && n > 0
    Layout.minimumWidth: !vertical ? n * Math.floor(dockCell.size) : 0
    Layout.preferredWidth: !vertical ? n * dockCell.size : -1
    Layout.maximumWidth: !vertical ? n * dockCell.preferredSize : Infinity
    Layout.minimumHeight: vertical ? n * Math.floor(dockCell.size) : 0
    Layout.preferredHeight: vertical ? n * dockCell.size : -1
    Layout.maximumHeight: vertical ? n * dockCell.preferredSize : Infinity

    // --- which windows are minimized ------------------------------------------------
    TaskManager.TasksModel {
        id: tasksModel
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: false
        filterByScreen: false
        filterByActivity: false
        filterNotMinimized: false
        filterHidden: false
    }

    Repeater {
        model: tasksModel
        delegate: Item {
            id: row
            required property var model
            required property int index
            visible: false
            readonly property string wid: row.model.IsWindow && row.model.WinIdList && row.model.WinIdList.length
                ? String(row.model.WinIdList[0]) : ""
            readonly property bool minimized: row.model.IsMinimized === true
            readonly property string title: row.model.display ?? ""
            readonly property var icon: row.model.decoration
            onMinimizedChanged: root.track(row)
            onWidChanged: root.track(row)
            Component.onCompleted: root.track(row)
            Component.onDestruction: root.forget(row.wid)
        }
    }

    function track(row): void {
        if (!row.wid) return;
        if (!row.minimized) { forget(row.wid); return; }
        const r = Object.assign({}, rows); r[row.wid] = row; rows = r;
        if (order.indexOf(row.wid) < 0) {
            // the picture dock-shots took last, read again now
            const v = Object.assign({}, revs); v[row.wid] = Date.now(); revs = v;
            order = order.concat([row.wid]);
        }
    }
    function forget(wid: string): void {
        if (!wid || order.indexOf(wid) < 0) return;
        order = order.filter(w => w !== wid);
        const r = Object.assign({}, rows); delete r[wid]; rows = r;
        const v = Object.assign({}, revs); delete v[wid]; revs = v;
    }
    function activate(wid: string): void {
        const row = rows[wid];
        if (row) tasksModel.requestActivate(tasksModel.makeModelIndex(row.index));
    }
    function close(wid: string): void {
        const row = rows[wid];
        if (row) tasksModel.requestClose(tasksModel.makeModelIndex(row.index));
    }

    // --- the Dock items -------------------------------------------------------------
    fullRepresentation: Item {
        id: strip

        Repeater {
            model: root.order
            delegate: Item {
                id: slot
                required property string modelData
                required property int index
                readonly property var row: root.rows[slot.modelData] ?? null
                readonly property real rev: root.revs[slot.modelData] ?? 0
                readonly property real step: (root.vertical ? strip.height : strip.width) / Math.max(1, root.n)
                x: root.vertical ? 0 : index * step
                y: root.vertical ? index * step : 0
                width: root.vertical ? strip.width : step
                height: root.vertical ? step : strip.height

                NativeLauncher.DockIcon {
                    id: dockIcon
                    anchors.fill: parent
                    inPanel: root.inPanel
                    location: Plasmoid.location
                    source: ""
                    active: false
                    hovered: false
                    // the Dock's magnification, like the Trash next to it
                    readonly property var dockManager: NativeLauncher.DockMetrics.cells.find(c => c.taskManager && c.panelWindow === dockIcon.Window.window)?.applet ?? null
                    onDockManagerChanged: if (dockManager && dockManager.registerDockIcon) dockManager.registerDockIcon(dockIcon)
                    Component.onDestruction: if (dockManager && dockManager.unregisterDockIcon) dockManager.unregisterDockIcon(dockIcon)
                    transform: [
                        Scale {
                            origin.x: dockIcon.width / 2
                            origin.y: dockIcon.iconItem.parent.y + dockIcon.iconItem.y + dockIcon.iconItem.height
                            xScale: yScale
                            yScale: 1.0 + (dockIcon.dockManager?.dockGrowthOf ? dockIcon.dockManager.dockGrowthOf(dockIcon) : 0)
                            Behavior on yScale { enabled: dockIcon.dockManager?.dockPointerEdge ?? true; NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
                        },
                        Translate {
                            x: dockIcon.dockManager?.dockShiftOf ? dockIcon.dockManager.dockShiftOf(dockIcon) : 0
                            Behavior on x { enabled: dockIcon.dockManager?.dockPointerEdge ?? true; NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
                        }
                    ]
                }

                // drawn in the icon's own box, so it lines up and grows with the icons
                Item {
                    parent: dockIcon.iconItem
                    anchors.fill: parent
                    // app artwork fills 56 of 64 px of its box: the picture takes the same room
                    readonly property real box: Math.min(width, height) * 56 / 64
                    readonly property real ratio: thumb.status === Image.Ready && thumb.sourceSize.height > 0
                        ? thumb.sourceSize.width / thumb.sourceSize.height : 1

                    Kirigami.ShadowedImage {
                        id: thumb
                        anchors.centerIn: parent
                        width: parent.ratio >= 1 ? parent.box : parent.box * parent.ratio
                        height: parent.ratio >= 1 ? parent.box / parent.ratio : parent.box
                        visible: status === Image.Ready
                        source: slot.rev > 0 ? "file://" + root.picture(slot.modelData) + "?" + slot.rev : ""
                        asynchronous: true
                        mipmap: true
                        color: "transparent"
                        radius: Math.max(1.5, width * 0.03)
                        shadow.size: Math.max(3, width * 0.08)
                        shadow.yOffset: 1
                        shadow.color: Qt.rgba(0, 0, 0, 0.35)
                    }
                    // the app's icon in the picture's corner
                    Kirigami.Icon {
                        visible: thumb.visible
                        source: slot.row ? slot.row.icon : ""
                        // drawn at full size, then shrunk: the theme's 16 px icons are outlines
                        readonly property real side: Math.round(parent.box * 0.4)
                        width: 64
                        height: 64
                        smooth: true
                        transformOrigin: Item.TopLeft
                        scale: side / 64
                        x: thumb.x + thumb.width - side * 0.8
                        y: thumb.y + thumb.height - side * 0.8
                    }
                    // no picture (yet): the app's icon
                    Kirigami.Icon {
                        visible: !thumb.visible
                        anchors.fill: parent
                        source: slot.row ? slot.row.icon : "window"
                    }
                }

                PlasmaCore.ToolTipArea {
                    id: tip
                    anchors.fill: parent
                    mainText: slot.row ? slot.row.title : ""
                    // the name at once, like the rest of the Dock
                    onContainsMouseChanged: if (containsMouse) showToolTip()
                    HoverHandler {
                        margin: 6
                        readonly property real sceneX: hovered ? point.scenePosition.x : -1
                        onSceneXChanged: {
                            const m = dockIcon.dockManager;
                            if (!m || !m.setDockPointer) return;
                            if (sceneX >= 0) m.setDockPointer(sceneX); else m.leaveDockPointer();
                        }
                    }
                    MouseArea {
                        anchors.fill: parent
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        onClicked: mouse => {
                            if (mouse.button === Qt.RightButton) {
                                menu.open(mouse.x, mouse.y);
                            } else {
                                root.activate(slot.modelData);
                            }
                        }
                    }
                }

                PlasmaExtras.Menu {
                    id: menu
                    visualParent: slot
                    PlasmaExtras.MenuItem {
                        text: i18n("Open")
                        onClicked: root.activate(slot.modelData)
                    }
                    PlasmaExtras.MenuItem {
                        text: i18n("Close")
                        onClicked: root.close(slot.modelData)
                    }
                }
            }
        }
    }
}

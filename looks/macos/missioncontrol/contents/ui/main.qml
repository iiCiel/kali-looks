// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: Mission Control as in macOS 26. Open windows spread over the wallpaper, the
// desktops ("spaces") in a bar along the top that opens up under the pointer, the Dock in
// its place. Also App Exposé: the same with only the front app's windows.
import QtQuick
import QtQuick.Effects
import org.kde.kwin as KWin

KWin.SceneEffect {
    id: effect

    property bool organized: false
    property string onlyApp: ""          // App Exposé: this app's windows only
    readonly property int time: 280

    function open(app) {
        onlyApp = app;
        organized = false;
        visible = true;
        spread.restart();
    }
    function close() {
        organized = false;
        hide.restart();
    }
    function toggle(app) {
        if (visible && organized)
            close();
        else
            open(app);
    }
    function pick(window) {
        KWin.Workspace.activeWindow = window;
        close();
    }

    Timer { id: spread; interval: 16; onTriggered: effect.organized = true }
    Timer { id: hide; interval: effect.time + 20; onTriggered: if (!effect.organized) effect.visible = false }

    KWin.ShortcutHandler {
        name: "Mission Control"
        text: "Mission Control"
        sequence: "Ctrl+Up"
        onActivated: effect.toggle("")
    }
    KWin.ShortcutHandler {
        name: "App Expose"
        text: "Application Windows"
        sequence: "Ctrl+Down"
        onActivated: {
            const front = KWin.Workspace.activeWindow;
            effect.toggle(front && front.normalWindow ? String(front.resourceClass) : "");
        }
    }

    delegate: Item {
        id: view

        readonly property QtObject targetScreen: KWin.SceneView.screen
        readonly property bool organized: effect.organized
        readonly property var desktops: KWin.Workspace.desktops
        readonly property bool barOpen: barHover.hovered
        readonly property real barHeight: barOpen ? 196 : 46
        focus: true

        Keys.onEscapePressed: effect.close()
        Keys.onPressed: event => {
            // the shortcut that opened it closes it (the effect has the keyboard while it's open)
            if ((event.modifiers & Qt.ControlModifier) && (event.key === Qt.Key_Up || event.key === Qt.Key_Down)) {
                effect.close();
                event.accepted = true;
                return;
            }
            if (event.key === Qt.Key_Left || event.key === Qt.Key_Right) {
                const at = desktops.indexOf(KWin.Workspace.currentDesktop) + (event.key === Qt.Key_Left ? -1 : 1);
                if (at >= 0 && at < desktops.length)
                    KWin.Workspace.currentDesktop = desktops[at];
                event.accepted = true;
            }
        }

        KWin.WindowModel { id: windows }

        // Rows of windows at one common scale, in the order they sit on the screen, and never
        // larger than life.
        function arrange() {
            const area = Qt.rect(48, 76, width - 96, height - 76 - 124);
            const cells = [];
            for (let i = 0; i < spread.count; ++i) {
                const cell = spread.itemAt(i);
                if (cell && cell.shown)
                    cells.push(cell);
            }
            if (!cells.length || area.width <= 0)
                return;
            const gap = 36;
            cells.sort((a, b) => (a.fromY + a.fromH / 2) - (b.fromY + b.fromH / 2) || a.fromX - b.fromX);
            let best = null;
            for (let rows = 1; rows <= cells.length; ++rows) {
                const per = Math.ceil(cells.length / rows);
                const lines = [];
                for (let i = 0; i < cells.length; i += per)
                    lines.push(cells.slice(i, i + per).sort((a, b) => (a.fromX + a.fromW / 2) - (b.fromX + b.fromW / 2)));
                let scale = 1;
                let tall = 0;
                for (const line of lines) {
                    scale = Math.min(scale, (area.width - gap * (line.length - 1)) / line.reduce((s, c) => s + c.fromW, 0));
                    tall += Math.max(...line.map(c => c.fromH));
                }
                scale = Math.min(scale, (area.height - gap * (lines.length - 1)) / tall);
                if (!best || scale > best.scale + 0.001)
                    best = {scale: scale, lines: lines, tall: tall};
            }
            const s = best.scale;
            let y = area.y + (area.height - best.tall * s - gap * (best.lines.length - 1)) / 2;
            for (const line of best.lines) {
                const high = Math.max(...line.map(c => c.fromH)) * s;
                let x = area.x + (area.width - line.reduce((t, c) => t + c.fromW * s, 0) - gap * (line.length - 1)) / 2;
                for (const cell of line) {
                    cell.to = Qt.rect(Math.round(x), Math.round(y + (high - cell.fromH * s) / 2), Math.round(cell.fromW * s), Math.round(cell.fromH * s));
                    x += cell.fromW * s + gap;
                }
                y += high + gap;
            }
        }
        Timer { id: arranger; interval: 0; onTriggered: view.arrange() }
        onWidthChanged: arranger.restart()
        onHeightChanged: arranger.restart()

        function isWindow(w) {
            return w && !w.deleted && w.managed && (w.normalWindow || w.dialog) && !w.skipSwitcher && !w.skipTaskbar && !w.minimized;
        }
        function onDesktop(w, desktop) {
            return !w.desktops.length || w.desktops.indexOf(desktop) !== -1;
        }

        KWin.DesktopBackground {
            anchors.fill: parent
            activity: KWin.Workspace.currentActivity
            desktop: KWin.Workspace.currentDesktop
            outputName: view.targetScreen.name
        }
        TapHandler { onTapped: effect.close() }

        // the Dock stays where it is
        Repeater {
            model: windows
            KWin.WindowThumbnail {
                required property QtObject window
                visible: window.dock && window.output === view.targetScreen && window.y > view.targetScreen.geometry.y + 200
                wId: window.internalId
                x: window.x - view.targetScreen.geometry.x
                y: window.y - view.targetScreen.geometry.y
                width: window.width
                height: window.height
            }
        }

        Item {
            id: stage
            anchors.fill: parent
            z: 1
            // room for the open bar: everything a little smaller, away from it
            transformOrigin: Item.Bottom
            scale: view.barOpen && view.organized ? 1 - 150 / view.height : 1
            Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
        }
        Repeater {
            id: spread
            parent: stage
            model: windows
            onItemAdded: arranger.restart()
            onItemRemoved: arranger.restart()

            Item {
                id: cell
                required property QtObject window
                readonly property bool shown: view.isWindow(window) && window.output === view.targetScreen
                    && view.onDesktop(window, KWin.Workspace.currentDesktop)
                    && (!effect.onlyApp || String(window.resourceClass) === effect.onlyApp)
                readonly property real fromX: window.x - view.targetScreen.geometry.x
                readonly property real fromY: window.y - view.targetScreen.geometry.y
                readonly property real fromW: window.width
                readonly property real fromH: window.height
                property rect to: Qt.rect(fromX, fromY, fromW, fromH)
                onShownChanged: arranger.restart()

                visible: shown
                z: drag.active ? 1000 : window.stackingOrder
                x: view.organized ? to.x : fromX
                y: view.organized ? to.y : fromY
                width: view.organized ? to.width : fromW
                height: view.organized ? to.height : fromH
                Behavior on x { enabled: effect.visible; NumberAnimation { duration: effect.time; easing.type: Easing.OutCubic } }
                Behavior on y { enabled: effect.visible; NumberAnimation { duration: effect.time; easing.type: Easing.OutCubic } }
                Behavior on width { enabled: effect.visible; NumberAnimation { duration: effect.time; easing.type: Easing.OutCubic } }
                Behavior on height { enabled: effect.visible; NumberAnimation { duration: effect.time; easing.type: Easing.OutCubic } }

                Item {
                    id: picture
                    width: cell.width
                    height: cell.height
                    readonly property real radius: 20 * cell.width / Math.max(1, cell.fromW)
                    scale: drag.active ? 0.45 : 1
                    Behavior on scale { NumberAnimation { duration: 150 } }
                    Drag.active: drag.active
                    Drag.source: cell
                    Drag.keys: ["mission-control"]
                    Drag.hotSpot: Qt.point(width / 2, height / 2)

                    // soft shadow
                    Repeater {
                        model: 8
                        Rectangle {
                            required property int index
                            anchors.fill: parent
                            anchors.margins: -2 - index * 3
                            anchors.topMargin: 6 - index * 3
                            anchors.bottomMargin: -10 - index * 3
                            radius: 18 + index * 3
                            color: "black"
                            opacity: 0.035
                        }
                    }
                    // round corners: the thumbnail is the window's own square picture
                    Item {
                        anchors.fill: parent
                        layer.enabled: true
                        layer.effect: MultiEffect {
                            maskEnabled: true
                            maskSource: corners
                            maskThresholdMin: 0.5
                            maskSpreadAtMin: 1
                        }
                        KWin.WindowThumbnail {
                            anchors.fill: parent
                            wId: cell.window.internalId
                        }
                    }
                    Item {
                        id: corners
                        anchors.fill: parent
                        visible: false
                        layer.enabled: true
                        Rectangle { anchors.fill: parent; radius: picture.radius }
                    }
                    // the window under the pointer: blue outline and its title
                    Rectangle {
                        visible: hover.hovered && view.organized && !drag.active
                        anchors.fill: parent
                        anchors.margins: -4
                        radius: picture.radius + 4
                        color: "transparent"
                        border.width: 4
                        border.color: "#0a84ff"
                    }
                    Rectangle {
                        visible: hover.hovered && view.organized && !drag.active
                        anchors.horizontalCenter: parent.horizontalCenter
                        anchors.bottom: parent.bottom
                        anchors.bottomMargin: 14
                        width: title.width + 24
                        height: 30
                        radius: 15
                        color: "#c8202024"
                        Text {
                            id: title
                            anchors.centerIn: parent
                            width: Math.min(implicitWidth, cell.width - 60)
                            elide: Text.ElideMiddle
                            text: cell.window.caption
                            textFormat: Text.PlainText
                            color: "white"
                            font.family: "SF Pro Text"
                            font.pixelSize: 13
                            font.weight: Font.Medium
                        }
                    }
                }
                HoverHandler { id: hover }
                TapHandler { onTapped: effect.pick(cell.window) }
                DragHandler {
                    id: drag
                    target: picture
                    onActiveChanged: if (!active) {
                        picture.Drag.drop();
                        picture.x = 0;
                        picture.y = 0;
                    }
                }
            }
        }

        // the desktops along the top
        Item {
            id: bar
            width: parent.width
            height: view.barHeight
            y: view.organized ? 0 : -height
            z: 2
            clip: true
            Behavior on y { NumberAnimation { duration: effect.time; easing.type: Easing.OutCubic } }
            Behavior on height { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
            HoverHandler { id: barHover }
            Rectangle { anchors.fill: parent; color: "white"; opacity: 0.32 }

            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                y: view.barOpen ? 30 : 12
                spacing: 40
                Repeater {
                    model: view.desktops
                    Item {
                        id: space
                        required property QtObject modelData
                        required property int index
                        readonly property bool current: modelData === KWin.Workspace.currentDesktop
                        width: view.barOpen ? 196 : label.implicitWidth + 24
                        height: view.barOpen ? 156 : 24

                        Item {
                            id: mini
                            visible: view.barOpen
                            width: 196
                            height: Math.round(196 * view.height / view.width)
                            clip: true
                            KWin.DesktopBackground {
                                width: view.width; height: view.height
                                transformOrigin: Item.TopLeft
                                scale: 196 / view.width
                                activity: KWin.Workspace.currentActivity
                                desktop: space.modelData
                                outputName: view.targetScreen.name
                            }
                            Repeater {
                                model: windows
                                KWin.WindowThumbnail {
                                    required property QtObject window
                                    readonly property real k: 196 / view.width
                                    visible: view.isWindow(window) && window.output === view.targetScreen && view.onDesktop(window, space.modelData)
                                    z: window.stackingOrder
                                    wId: window.internalId
                                    x: (window.x - view.targetScreen.geometry.x) * k
                                    y: (window.y - view.targetScreen.geometry.y) * k
                                    width: window.width * k
                                    height: window.height * k
                                }
                            }
                        }
                        Rectangle {
                            visible: view.barOpen && (space.current || drop.containsDrag)
                            anchors.fill: mini
                            anchors.margins: -4
                            radius: 4
                            color: "transparent"
                            border.width: 3
                            border.color: "#0a84ff"
                        }
                        Text {
                            id: label
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.bottom: parent.bottom
                            anchors.bottomMargin: 4
                            text: "Desktop " + (space.index + 1)
                            color: "#1d1d1f"
                            opacity: space.current || view.barOpen ? 1 : 0.6
                            font.family: "SF Pro Text"
                            font.pixelSize: 13
                            font.weight: Font.Medium
                        }
                        HoverHandler { id: spaceHover }
                        TapHandler {
                            gesturePolicy: TapHandler.WithinBounds // or the wallpaper behind takes the click too
                            onTapped: {
                                if (space.current)
                                    effect.close();
                                else
                                    KWin.Workspace.currentDesktop = space.modelData;
                            }
                        }
                        DropArea {
                            id: drop
                            anchors.fill: parent
                            keys: ["mission-control"]
                            onDropped: event => { event.source.window.desktops = [space.modelData]; }
                        }
                        // close a desktop: its windows go to the one before it
                        Rectangle {
                            visible: view.barOpen && spaceHover.hovered && view.desktops.length > 1
                            x: -9; y: -9
                            width: 22; height: 22; radius: 11
                            color: "#e8f2f2f5"
                            Text { anchors.centerIn: parent; anchors.verticalCenterOffset: -1; text: "×"; color: "#3a3a3c"; font.pixelSize: 18 }
                            TapHandler {
                                gesturePolicy: TapHandler.WithinBounds
                                onTapped: KWin.Workspace.removeDesktop(space.modelData)
                            }
                        }
                    }
                }
            }
            Rectangle {
                visible: view.barOpen
                anchors.right: parent.right
                anchors.rightMargin: 28
                y: 80
                width: 40; height: 40; radius: 20
                color: plus.hovered ? "#b0ffffff" : "#80ffffff"
                Rectangle { anchors.centerIn: parent; width: 18; height: 2.5; radius: 1; color: "#1d1d1f" }
                Rectangle { anchors.centerIn: parent; width: 2.5; height: 18; radius: 1; color: "#1d1d1f" }
                HoverHandler { id: plus }
                TapHandler { gesturePolicy: TapHandler.WithinBounds; onTapped: KWin.Workspace.createDesktop(view.desktops.length, "Desktop " + (view.desktops.length + 1)) }
            }
        }

        Component.onCompleted: forceActiveFocus()
    }
}

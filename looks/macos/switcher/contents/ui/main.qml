// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: the ⌘Tab app switcher of macOS 26 Tahoe. One big icon per app in a row, a
// gray rounded square behind the chosen one and its name under it. Sizes measured on a
// real Tahoe screenshot (1470 points wide). apps.js names the apps (mac-details.py).
import QtQuick
import org.kde.plasma.core as PlasmaCore
import org.kde.kwin as KWin
import org.kde.kirigami as Kirigami
import "apps.js" as Apps

KWin.TabBoxSwitcher {
    id: tabBox

    function windowOf(id): var {
        return KWin.Workspace.windows.find(w => String(w.internalId) === String(id)) ?? null;
    }
    function appOf(id): var {
        const w = windowOf(id);
        if (!w) return null;
        for (const key of [w.desktopFileName, w.resourceClass, w.resourceName]) {
            const app = Apps.byClass[String(key || "").toLowerCase().replace(/\.desktop$/, "")];
            if (app) return app;
        }
        return null;
    }
    function nameOf(id, caption: string): string {
        const app = appOf(id);
        // else a window title ends with its app's name: "Downloads — Finder"
        return app ? app[0] : String(caption || "").split(/ [—–-] /).pop();
    }

    Instantiator {
        active: tabBox.visible
        delegate: PlasmaCore.Dialog {
            location: PlasmaCore.Types.Floating
            visible: true
            flags: Qt.Popup | Qt.X11BypassWindowManagerHint
            x: tabBox.screenGeometry.x + Math.round((tabBox.screenGeometry.width - width) / 2)
            y: tabBox.screenGeometry.y + Math.round((tabBox.screenGeometry.height - height) / 2)

            mainItem: FocusScope {
                id: box
                focus: true
                readonly property int count: Math.max(1, row.count)
                // icons shrink to fit when many apps are open, as on a Mac
                readonly property int pitch: Math.min(137, Math.floor((tabBox.screenGeometry.width * 0.92 - 24) / count))
                readonly property int iconSize: Math.round(pitch * 104 / 137)
                width: row.count * pitch + 12
                height: Math.round(pitch * 1.0) + 26

                ListView {
                    id: row
                    x: 6
                    y: 2
                    width: parent.width - 12
                    height: parent.height
                    orientation: ListView.Horizontal
                    interactive: false
                    focus: true
                    model: tabBox.model
                    currentIndex: tabBox.currentIndex
                    highlightMoveDuration: 0
                    highlightResizeDuration: 0

                    delegate: Item {
                        id: cell
                        readonly property var app: tabBox.appOf(model.windowId)
                        readonly property bool current: ListView.isCurrentItem
                        width: box.pitch
                        height: ListView.view.height
                        Accessible.role: Accessible.ListItem
                        Accessible.name: tabBox.nameOf(model.windowId, model.caption)

                        Rectangle {
                            visible: cell.current
                            anchors.centerIn: icon
                            width: icon.width + 6
                            height: width
                            radius: width * 0.25
                            color: Qt.alpha(Kirigami.Theme.textColor, 0.28)
                        }
                        Kirigami.Icon {
                            id: icon
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: Math.round((box.pitch - height) / 2)
                            // the icon theme's rounded squares fill 88% of their box
                            width: Math.round(box.iconSize / 0.88)
                            height: width
                            roundToIconSize: false
                            source: cell.app && cell.app[1] ? cell.app[1] : model.icon
                        }
                        Text {
                            visible: cell.current
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: box.pitch + 2
                            width: Math.min(implicitWidth, box.pitch * 1.6)
                            text: tabBox.nameOf(model.windowId, model.caption)
                            color: Kirigami.Theme.textColor
                            font.pixelSize: 13
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                            textFormat: Text.PlainText
                        }
                        MouseArea {
                            anchors.fill: parent
                            hoverEnabled: true
                            property bool moved: false
                            onPositionChanged: { if (moved) tabBox.currentIndex = index; moved = true; }
                            onClicked: tabBox.model.activate(index)
                        }
                    }
                    Connections {
                        target: tabBox
                        function onCurrentIndexChanged() { row.currentIndex = tabBox.currentIndex; }
                    }
                }
                Keys.onPressed: event => {
                    if (event.key === Qt.Key_Left) row.decrementCurrentIndex();
                    else if (event.key === Qt.Key_Right) row.incrementCurrentIndex();
                    else return;
                    tabBox.currentIndex = row.currentIndex;
                }
            }
        }
    }
}

// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: the widgets under the notifications in Notification Center: the calendar (the
// day on the left, its month on the right; scroll or use the arrow keys for other months)
// and the Edit Widgets button.
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Support
import "../../../org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui" as Controls

Item {
    id: widgets
    property int offset: 0                   // months from this one
    property date today: new Date()
    signal done()
    implicitHeight: card.height + 12 + edit.height
    readonly property var surfaces: [
        {x: card.x, y: card.y, width: card.width, height: card.height, radius: card.cornerRadius, fill: card.fillColor},
        {x: edit.x, y: edit.y, width: edit.width, height: edit.height, radius: edit.height / 2, fill: edit.color}]

    function reset() { today = new Date(); offset = 0; }

    Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }

    Controls.NotificationSurface {
        id: card
        width: parent.width
        height: 166
        cornerRadius: 24
        materialComponent: "kali-looks-widget"
        lightFallback: 0.94      // widgets are solid cards, not glass
        darkFallback: 0.86
        padding: 0
        leftPadding: 0; rightPadding: 0; topPadding: 0; bottomPadding: 0
        Accessible.name: month.text
        readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        readonly property color red: dark ? "#ff494e" : "#ff383e"
        readonly property date first: new Date(widgets.today.getFullYear(), widgets.today.getMonth() + widgets.offset, 1, 12)
        readonly property int leading: first.getDay()
        readonly property int count: new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate()
        readonly property int weeks: Math.ceil((leading + count) / 7)

        WheelHandler { onWheel: event => { if (event.angleDelta.y !== 0) widgets.offset += event.angleDelta.y > 0 ? -1 : 1; } }
        TapHandler { onTapped: widgets.offset = 0 }

        Text {
            x: 18; y: 16
            text: Qt.locale().dayName(widgets.today.getDay(), Locale.LongFormat).toLocaleUpperCase()
            color: card.red
            font.family: "SF Pro Text"; font.pixelSize: 11; font.weight: Font.DemiBold
        }
        Text {
            x: 17; y: 27
            text: widgets.today.getDate()
            color: Kirigami.Theme.textColor
            font.family: "SF Pro Display"; font.pixelSize: 40
        }
        Text {
            id: month
            x: 178; y: 16
            text: Qt.locale().standaloneMonthName(card.first.getMonth(), Locale.LongFormat).toLocaleUpperCase()
                + (card.first.getFullYear() === widgets.today.getFullYear() ? "" : " " + card.first.getFullYear())
            color: card.red
            font.family: "SF Pro Text"; font.pixelSize: 11; font.weight: Font.DemiBold
        }
        Grid {
            x: 172; y: 33
            columns: 7
            Repeater {
                model: 7 + card.weeks * 7
                Item {
                    required property int index
                    readonly property bool heading: index < 7
                    readonly property int weekday: index % 7
                    readonly property int day: index - 6 - card.leading
                    readonly property bool valid: !heading && day > 0 && day <= card.count
                    readonly property bool current: valid && widgets.offset === 0 && day === widgets.today.getDate()
                    width: 22
                    height: heading ? 18 : Math.min(20, 98 / card.weeks)
                    Rectangle {
                        visible: parent.current
                        anchors.centerIn: parent
                        width: 19; height: 19; radius: 9.5
                        color: card.red
                    }
                    Text {
                        anchors.centerIn: parent
                        text: parent.heading ? Qt.locale().standaloneDayName(parent.weekday, Locale.NarrowFormat) : parent.valid ? parent.day : ""
                        color: parent.current ? "white" : Kirigami.Theme.textColor
                        opacity: !parent.current && (parent.weekday === 0 || parent.weekday === 6) ? 0.55 : 1
                        font.family: "SF Pro Text"; font.pixelSize: 11; font.weight: Font.DemiBold
                    }
                }
            }
        }
    }
    Rectangle {
        id: edit
        // whole, even numbers: the glass behind it only follows shapes on whole pixels
        x: (parent.width - width) / 2
        y: card.height + 12
        width: 2 * Math.ceil(editLabel.implicitWidth / 2) + 22
        height: 24
        radius: 12
        color: card.dark ? Qt.rgba(1, 1, 1, editHover.hovered ? 0.24 : 0.16) : Qt.rgba(0.5, 0.5, 0.52, editHover.hovered ? 0.34 : 0.22)
        Text {
            id: editLabel
            anchors.centerIn: parent
            text: i18n("Edit Widgets")
            color: Kirigami.Theme.textColor
            font.family: "SF Pro Text"; font.pixelSize: 11; font.weight: Font.Medium
        }
        HoverHandler { id: editHover }
        TapHandler { onTapped: { widgets.done(); runner.connectSource("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.toggleWidgetExplorer"); } }
        Accessible.role: Accessible.Button
        Accessible.name: editLabel.text
    }
}

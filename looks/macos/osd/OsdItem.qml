// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: the inside of macOS Tahoe's volume and brightness display: what it's for,
// a slim bar between a small and a large symbol, and its row of ticks. Messages without
// a value (Wi-Fi off, touchpad on…) show as one line.
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.volume as Volume

Item {
    id: root
    property int timeout: 1500
    property var osdValue
    property int osdMaxValue: 100
    property string osdAdditionalText: ""
    property string icon
    property bool showingProgress: false

    readonly property bool sound: /volume|microphone|headset|headphone|speaker/.test(icon)
    readonly property bool microphone: /microphone/.test(icon)
    readonly property bool keyboard: /keyboard/.test(icon)
    readonly property var sink: Volume.PreferredDevice.sink
    readonly property string output: {
        if (!sink) return i18n("Sound");
        const port = sink.ports && sink.ports[sink.activePortIndex] ? String(sink.ports[sink.activePortIndex].description || "") : "";
        // the laptop's own output: "Speakers", "Headphones"; anything else by its name
        return port !== "" && !/bluez/.test(String(sink.name || "")) && /speaker|headphone/i.test(port) ? port.replace(/^Speaker$/, "Speakers") : String(sink.description || i18n("Sound"));
    }
    readonly property string symbols: Qt.resolvedUrl("symbols/")
    readonly property real fraction: Math.max(0, Math.min(1, Number(osdValue) / Math.max(1, osdMaxValue)))
    readonly property color ink: Kirigami.Theme.textColor

    implicitWidth: showingProgress ? 276 : Math.max(180, Math.min(420, message.implicitWidth + (line.visible ? 30 : 0) + 28))
    implicitHeight: showingProgress ? 56 : 36

    Text {
        id: title
        visible: root.showingProgress
        x: 12
        y: 5
        width: parent.width - 24
        text: root.microphone ? i18n("Microphone") : root.sound ? root.output : root.keyboard ? i18n("Keyboard Brightness")
            : root.osdAdditionalText !== "" ? root.osdAdditionalText.replace(/^Built-in Screen$/, "Built-in Display") : i18n("Display")
        color: root.ink
        font.pixelSize: 13
        font.weight: Font.DemiBold
        elide: Text.ElideRight
        textFormat: Text.PlainText
    }
    component Symbol: Kirigami.Icon {
        property string symbol
        source: symbol === "" ? "" : root.symbols + "mttkde-control-" + symbol + ".svg"
        isMask: true
        color: root.ink
        width: 18
        height: 18
        roundToIconSize: false
    }
    Symbol {
        visible: root.showingProgress
        x: 9
        anchors.verticalCenter: track.verticalCenter
        symbol: root.sound ? (root.fraction === 0 ? "speaker-off" : "speaker-low") : "sun-low"
    }
    Symbol {
        visible: root.showingProgress
        x: parent.width - width - 9
        anchors.verticalCenter: track.verticalCenter
        symbol: root.sound ? "speaker" : "sun"
    }
    Rectangle {
        id: track
        visible: root.showingProgress
        x: 34
        y: 32
        width: parent.width - 68
        height: 5
        radius: 2.5
        color: Qt.alpha(root.ink, 0.18)
        Rectangle {
            width: Math.max(root.fraction > 0 ? parent.height : 0, parent.width * root.fraction)
            height: parent.height
            radius: parent.radius
            color: root.ink
            Behavior on width { NumberAnimation { duration: 90; easing.type: Easing.OutCubic } }
        }
    }
    Repeater {
        model: root.showingProgress ? 17 : 0
        Rectangle {
            required property int index
            x: track.x + 4 + index * (track.width - 8) / 16 - 1
            y: track.y + track.height + 4
            width: 2
            height: 2
            radius: 1
            color: Qt.alpha(root.ink, 0.35)
        }
    }
    Kirigami.Icon {
        id: line
        visible: !root.showingProgress && valid
        x: 12
        anchors.verticalCenter: parent.verticalCenter
        width: 20
        height: 20
        source: root.icon
    }
    Text {
        id: message
        visible: !root.showingProgress
        x: line.visible ? 40 : 14
        width: parent.width - x - 12
        anchors.verticalCenter: parent.verticalCenter
        text: root.showingProgress ? "" : String(root.osdValue ?? "")
        color: root.ink
        font.pixelSize: 13
        font.weight: Font.DemiBold
        elide: Text.ElideRight
        textFormat: Text.PlainText
    }
}

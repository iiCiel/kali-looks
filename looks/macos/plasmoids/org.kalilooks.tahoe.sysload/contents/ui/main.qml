// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: how busy the computer is, in the macOS Tahoe menu bar beside Claude's usage.
// Two small rows, CPU and RAM, each a bar and % used; amber from 75%, red from 90%.
// Hover for what's left; click to open Activity Monitor.
// The numbers are Activity Monitor's own (KDE's ksystemstats), shared by the menu bars on
// every screen.
// Built on the menu bar button of "macOS Tahoe Shell for KDE" (Lester Cordero Murillo and
// contributors, GPL-3.0), so it matches the icons next to it.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.ksysguard.sensors as Sensors
import org.kde.kirigami as Kirigami
import org.kde.mac.tahoe.launcher as Native
import "../../../org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui" as Controls

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    compactRepresentation: null

    // new numbers at most every 2 seconds
    component Reading: Sensors.Sensor {
        updateRateLimit: 2000
        readonly property bool known: status === Sensors.Sensor.Ready && value !== undefined
        readonly property real number: known ? Number(value) : 0
    }
    Reading { id: cpu; sensorId: "cpu/all/usage" }
    Reading { id: ramUsed; sensorId: "memory/physical/used" }
    Reading { id: ramTotal; sensorId: "memory/physical/total" }
    Reading { id: swapUsed; sensorId: "memory/swap/used" }

    readonly property bool ramKnown: ramUsed.known && ramTotal.number > 0
    readonly property int cpuPct: Math.round(Math.min(100, cpu.number))
    readonly property int ramPct: ramKnown ? Math.round(100 * ramUsed.number / ramTotal.number) : 0
    readonly property var rows: [
        { name: i18n("CPU"), known: cpu.known, pct: cpuPct },
        { name: i18n("RAM"), known: ramKnown, pct: ramPct }
    ]

    function gb(bytes) {
        return (bytes / 1073741824).toFixed(1) + " GB";
    }

    readonly property string details: {
        if (!cpu.known || !ramKnown) return i18n("Checking…");
        let s = i18n("CPU: <b>%1%</b> used, %2% left", cpuPct, 100 - cpuPct);
        s += "<br>" + i18n("RAM: <b>%1</b> left of %2", gb(ramTotal.number - ramUsed.number), gb(ramTotal.number));
        if (swapUsed.number > 0) s += "<br>" + i18n("Swap: %1 used", gb(swapUsed.number));
        return s + "<br><i>" + i18n("Click for Activity Monitor") + "</i>";
    }

    P5Support.DataSource {
        id: launcher
        engine: "executable"
        connectedSources: []
        onNewData: source => disconnectSource(source)
    }
    // kstart: as an app of its own, so it stays open when Plasma restarts
    function openMonitor() {
        launcher.connectSource("kstart --application org.kde.plasma-systemmonitor >/dev/null 2>&1");
    }

    // the menu bar's own color, amber when it's getting full, red when nearly so
    function tone(pct, base) {
        return pct >= 90 ? "#ff6961" : pct >= 75 ? "#ffb340" : base;
    }

    fullRepresentation: Item {
        id: button
        implicitWidth: grid.implicitWidth + 12
        implicitHeight: 30
        Layout.minimumWidth: implicitWidth
        Layout.maximumWidth: implicitWidth
        Layout.fillHeight: true
        Accessible.name: i18n("CPU %1%, RAM %2%", root.cpuPct, root.ramPct)
        Accessible.role: Accessible.Button

        Controls.PanelCapsule {
            pressed: pointer.pressed
            visible: pressed || pointer.containsMouse
        }
        Native.WallpaperInk {
            id: ink
            item: button
            base: Kirigami.Theme.textColor
            active: Plasmoid.location === PlasmaCore.Types.TopEdge
        }
        // room for the widest number, so the icons beside it don't shift as it changes
        TextMetrics {
            id: widest
            text: "100%"
            font.pixelSize: 9
            font.weight: Font.DemiBold
            font.family: "SF Pro Text"
            font.features: { "tnum": 1 }
        }

        GridLayout {
            id: grid
            anchors.centerIn: parent
            columns: 3
            rowSpacing: 0
            columnSpacing: 4

            Repeater {
                model: 2
                delegate: Text {
                    required property int index
                    Layout.row: index
                    Layout.column: 0
                    Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
                    text: root.rows[index].name
                    color: ink.foreground
                    opacity: 0.75
                    font.pixelSize: 9
                    font.weight: Font.Medium
                    font.family: "SF Pro Text"
                }
            }
            Repeater {
                model: 2
                delegate: Item {
                    required property int index
                    readonly property int pct: root.rows[index].pct
                    Layout.row: index
                    Layout.column: 1
                    Layout.alignment: Qt.AlignVCenter
                    implicitWidth: 16
                    implicitHeight: 3
                    Rectangle {
                        anchors.fill: parent
                        radius: height / 2
                        color: ink.foreground
                        opacity: 0.35
                    }
                    Rectangle {
                        width: Math.max(height, parent.width * Math.min(100, parent.pct) / 100)
                        height: parent.height
                        radius: height / 2
                        color: root.tone(parent.pct, ink.foreground)
                        visible: root.rows[parent.index].known
                    }
                }
            }
            Repeater {
                model: 2
                delegate: Text {
                    required property int index
                    readonly property var reading: root.rows[index]
                    Layout.row: index
                    Layout.column: 2
                    Layout.alignment: Qt.AlignVCenter
                    Layout.preferredWidth: Math.ceil(widest.advanceWidth)
                    horizontalAlignment: Text.AlignRight
                    text: reading.known ? reading.pct + "%" : "…"
                    color: root.tone(reading.pct, ink.foreground)
                    font.pixelSize: 9
                    font.weight: Font.DemiBold
                    font.family: "SF Pro Text"
                    font.features: { "tnum": 1 }
                }
            }
        }
        // its own hover text: Plasma shows a widget's toolTipMainText only over a compact icon
        PlasmaCore.ToolTipArea {
            anchors.fill: parent
            mainText: i18n("CPU and memory")
            subText: root.details
            textFormat: Text.StyledText
            location: Plasmoid.location
            MouseArea {
                id: pointer
                anchors.fill: parent
                hoverEnabled: true
                onClicked: root.openMonitor()
            }
        }
    }
}

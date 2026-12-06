// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: the Command Center's Focus timer (its Pomodoro) in the macOS Tahoe menu bar.
// While a focus period or a break is on, shows a small ring that fills up as it goes
// (tomato for focus, green for a break) and the time left ("24:12"), in the menu bar's own
// ink like the icons beside it. Hidden the rest of the time. Click for Pause / Resume,
// Skip break, Stop and save, and opening the Command Center.
// The clock lives in the Command Center's .data/focus.json (contents/code/focus.sh reads it,
// and only when it changed); this widget just counts down from it, so phone, page and menu
// bar always agree.
// Built on the menu bar button of "macOS Tahoe Shell for KDE" (Lester Cordero Murillo and
// contributors, GPL-3.0), so it matches the icons next to it.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.extras as PlasmaExtras
import org.kde.kirigami as Kirigami
import org.kde.mac.tahoe.launcher as Native
import "../../../org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui" as Controls

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    compactRepresentation: null

    property var active: null       // focus.json "active": {phase, plannedMs, elapsedBefore, runSince, task}
    property string stamp: ""       // the file's mtime-size when last read
    property double now: Date.now()
    property bool reading: false

    readonly property bool on: active !== null
    readonly property bool running: on && !!active.runSince
    readonly property bool isFocus: on && active.phase === "focus"
    readonly property string taskTitle: on && active.task && active.task.title ? active.task.title : ""
    readonly property double elapsedMs: on ? Math.max(0, (active.elapsedBefore || 0) + (running ? now - active.runSince : 0)) : 0
    readonly property double leftMs: on ? Math.max(0, active.plannedMs - elapsedMs) : 0
    readonly property real progress: on && active.plannedMs > 0 ? Math.min(1, elapsedMs / active.plannedMs) : 0

    function clock(ms) {
        const s = Math.ceil(ms / 1000), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
        const p = (n) => (n < 10 ? "0" : "") + n;
        return h > 0 ? h + ":" + p(m) + ":" + p(x) : p(m) + ":" + p(x);
    }
    function phaseName() {
        if (!on) return "";
        return active.phase === "focus" ? i18n("Focus") : active.phase === "long" ? i18n("Long break") : i18n("Short break");
    }

    Plasmoid.status: on ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    toolTipMainText: on ? phaseName() + (taskTitle ? " · " + taskTitle : "") : i18n("Focus")
    toolTipSubText: {
        if (!on) return "";
        if (!running) return i18n("Paused with %1 left · click for options", clock(leftMs));
        return i18n("Ends at %1 · click for options", Qt.formatDateTime(new Date(now + leftMs), "h:mm AP"));
    }

    readonly property string script: decodeURIComponent(Qt.resolvedUrl("../code/focus.sh").toString().replace("file://", ""))
    function read() {
        if (reading) return;
        reading = true;
        exec.connectSource("bash '" + script + "' state '" + stamp + "'");
    }
    function press(action) {
        exec.connectSource("bash '" + script + "' " + action + " #" + Date.now());
    }
    P5Support.DataSource {
        id: exec
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => {
            disconnectSource(source);
            if (source.indexOf("' state '") < 0) {     // a button: show its result at once
                root.stamp = "";
                root.reading = false;
                root.read();
                return;
            }
            root.reading = false;
            const out = (data["stdout"] || "");
            const nl = out.indexOf("\n");
            const s = (nl < 0 ? out : out.slice(0, nl)).trim();
            if (s === "none") { root.active = null; root.stamp = s; return; }
            const body = nl < 0 ? "" : out.slice(nl + 1).trim();
            if (!body) return;                         // unchanged
            try {
                root.active = JSON.parse(body).active || null;
                root.stamp = s;
            } catch (e) {
                // caught the file mid-write: read it again next time
            }
            root.now = Date.now();
        }
    }
    // the file only when it changed (a stat every 2 seconds); the countdown every second while it runs
    Timer { interval: 2000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.read() }
    Timer { interval: 1000; running: root.running; repeat: true; onTriggered: root.now = Date.now() }

    fullRepresentation: Item {
        id: button
        visible: root.on
        implicitWidth: visible ? row.implicitWidth + 14 : 0
        implicitHeight: 30
        Layout.minimumWidth: implicitWidth
        Layout.maximumWidth: implicitWidth
        Layout.fillHeight: true
        Accessible.name: root.toolTipMainText + " " + root.clock(root.leftMs)
        Accessible.role: Accessible.Button

        Controls.PanelCapsule {
            pressed: pointer.pressed || menu.status === PlasmaExtras.Menu.Open
            visible: pressed || pointer.containsMouse
        }
        Native.WallpaperInk {
            id: ink
            item: button
            base: Kirigami.Theme.textColor
            active: Plasmoid.location === PlasmaCore.Types.TopEdge
        }

        RowLayout {
            id: row
            anchors.centerIn: parent
            spacing: 5
            opacity: root.running ? 1 : 0.6

            // a ring that fills as the period goes; two bars in it while paused
            Canvas {
                id: ring
                Layout.alignment: Qt.AlignVCenter
                implicitWidth: 13
                implicitHeight: 13
                readonly property color track: ink.foreground
                readonly property color fill: root.isFocus ? "#ff6961" : "#30d158"
                readonly property real p: root.progress
                readonly property bool paused: root.on && !root.running
                onPChanged: requestPaint()
                onFillChanged: requestPaint()
                onTrackChanged: requestPaint()
                onPausedChanged: requestPaint()
                onPaint: {
                    const c = getContext("2d"), r = width / 2, w = 2;
                    c.reset();
                    c.lineWidth = w;
                    c.globalAlpha = 0.35;
                    c.strokeStyle = track;
                    c.beginPath(); c.arc(r, r, r - w / 2, 0, 2 * Math.PI); c.stroke();
                    c.globalAlpha = 1;
                    c.strokeStyle = fill;
                    c.lineCap = "round";
                    c.beginPath(); c.arc(r, r, r - w / 2, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * Math.max(0.02, p)); c.stroke();
                    if (paused) {
                        c.fillStyle = track;
                        c.fillRect(r - 2.5, r - 2.5, 1.6, 5);
                        c.fillRect(r + 0.9, r - 2.5, 1.6, 5);
                    }
                }
            }
            Text {
                Layout.alignment: Qt.AlignVCenter
                text: root.clock(root.leftMs)
                color: ink.foreground
                font.pixelSize: 12
                font.weight: Font.DemiBold
                font.family: "SF Pro Text"
                font.features: { "tnum": 1 }
            }
        }
        MouseArea {
            id: pointer
            anchors.fill: parent
            hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.RightButton
            onClicked: menu.openRelative()
        }

        PlasmaExtras.Menu {
            id: menu
            visualParent: button
            placement: PlasmaExtras.Menu.BottomPosedLeftAlignedPopup
            PlasmaExtras.MenuItem {
                text: root.phaseName() + (root.taskTitle ? ": " + root.taskTitle : "")
                enabled: false
            }
            PlasmaExtras.MenuItem {
                text: root.running ? i18n("Pause") : i18n("Resume")
                icon: root.running ? "media-playback-pause" : "media-playback-start"
                onClicked: root.press(root.running ? "pause" : "resume")
            }
            PlasmaExtras.MenuItem {
                visible: root.on && !root.isFocus
                text: i18n("Skip break")
                icon: "media-skip-forward"
                onClicked: root.press("skip")
            }
            PlasmaExtras.MenuItem {
                visible: root.isFocus
                text: i18n("Stop and save")
                icon: "media-playback-stop"
                onClicked: root.press("stop")
            }
            PlasmaExtras.MenuItem {
                text: i18n("Open Command Center")
                icon: "chronometer"
                onClicked: root.press("open")
            }
        }
    }
}

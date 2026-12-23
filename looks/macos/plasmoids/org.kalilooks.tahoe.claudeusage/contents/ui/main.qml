// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: Claude's usage in the macOS Tahoe menu bar, next to the Claude icon.
// Shows how much of the 5-hour limit is used and the time left until it resets
// ("19% · 2h 52m"), in the menu bar's own ink like the icons beside it. Hover for the
// week's usage too; click to check again now. When Claude Code's login has run out it says
// "Sign in" (click to do that); hidden only where Claude Code was never signed in.
// The numbers come from contents/code/usage.py (the same ones Claude Code's /usage shows).
// Built on the menu bar button of "macOS Tahoe Shell for KDE" (Lester Cordero Murillo and
// contributors, GPL-3.0), so it matches the icons next to it.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import org.kde.mac.tahoe.launcher as Native
import "../../../org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui" as Controls

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    compactRepresentation: null

    property var usage: null          // what usage.py printed last
    property bool checking: false
    property double now: Date.now()

    readonly property bool signedIn: usage === null || usage.signedIn !== false
    readonly property bool loginEnded: !signedIn && usage.ended === true
    readonly property bool shown: signedIn || loginEnded
    readonly property var session: usage && usage.session ? usage.session : null
    readonly property var week: usage && usage.week ? usage.week : null
    readonly property bool stale: !!(usage && usage.stale)

    function resetTime(w) {
        return w && w.resetsAt ? new Date(w.resetsAt).getTime() : 0;
    }
    // a window whose reset has passed starts again at 0%
    function usedPercent(w) {
        if (!w) return 0;
        const r = resetTime(w);
        return r && r <= now ? 0 : Math.round(w.percent);
    }
    function timeLeft(w) {
        const r = resetTime(w);
        if (!r || r <= now) return "";
        const mins = Math.ceil((r - now) / 60000);
        const d = Math.floor(mins / 1440), h = Math.floor(mins % 1440 / 60), m = mins % 60;
        if (d > 0) return d + "d " + h + "h";
        if (h > 0) return h + "h " + m + "m";
        return m + "m";
    }
    function resetClock(w, withDay) {
        const r = resetTime(w);
        if (!r || r <= now) return "";
        return Qt.formatDateTime(new Date(r), withDay ? "ddd h:mm AP" : "h:mm AP");
    }

    readonly property int sessionPct: usedPercent(session)
    readonly property string label: {
        if (usage === null) return "…";
        if (loginEnded) return i18n("Sign in");
        const l = timeLeft(session);
        return sessionPct + "%" + (l ? " · " + l : "");
    }

    Plasmoid.status: shown ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    toolTipMainText: i18n("Claude usage")
    toolTipTextFormat: Text.StyledText
    toolTipSubText: {
        if (usage === null) return i18n("Checking…");
        if (loginEnded) return i18n("Claude Code's login ran out. Click to sign in again.");
        let s = i18n("5-hour limit: <b>%1%</b> used", sessionPct);
        if (resetClock(session)) s += i18n(", resets at %1 (in %2)", resetClock(session), timeLeft(session));
        s += "<br>" + i18n("This week: <b>%1%</b> used", usedPercent(week));
        if (resetClock(week, true)) s += i18n(", resets %1", resetClock(week, true));
        const at = usage.fetchedAt ? Qt.formatDateTime(new Date(usage.fetchedAt), "h:mm AP") : "";
        if (stale && usage.error) s += "<br><i>" + i18n("Couldn't check (%1); numbers from %2", usage.error, at || "—") + "</i>";
        else if (at) s += "<br><i>" + i18n("Checked at %1 · click to check again", at) + "</i>";
        return s;
    }

    readonly property string script: decodeURIComponent(Qt.resolvedUrl("../code/usage.py").toString().replace("file://", ""))
    // Claude Code's own sign-in, in a terminal window of its own
    function signIn() {
        launcher.connectSource("setsid -f sh '" + script.replace("usage.py", "signin.sh") + "' >/dev/null 2>&1");
    }
    P5Support.DataSource {
        id: launcher
        engine: "executable"
        connectedSources: []
        onNewData: source => disconnectSource(source)
    }
    // usage.py decides whether to really ask (it keeps under the endpoint's rate limit)
    function check(clicked) {
        if (checking) return;
        checking = true;
        exec.connectSource("python3 '" + script + "'" + (clicked ? " --now" : ""));
    }
    P5Support.DataSource {
        id: exec
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => {
            disconnectSource(source);
            root.checking = false;
            try {
                root.usage = JSON.parse((data["stdout"] || "").trim());
            } catch (e) {
                console.warn("claudeusage:", data["stderr"]);
            }
            root.now = Date.now();
        }
    }
    // the numbers every minute (from usage.py's cache between real checks); the countdown every 15 seconds
    Timer { interval: 60000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.check() }
    Timer {
        interval: 15000; running: true; repeat: true
        onTriggered: {
            const was = root.resetTime(root.session);
            root.now = Date.now();
            if (root.loginEnded) root.check();   // signed in again yet?
            else if (was && was <= root.now && root.usage && root.usage.session && root.usage.session.percent > 0)
                root.check();   // the window just reset: get the new one
        }
    }

    // ink for a share of a limit: the menu bar's own color, amber near the limit, red at it
    function tone(pct, base) {
        return pct >= 90 ? "#ff6961" : pct >= 75 ? "#ffb340" : base;
    }

    fullRepresentation: Item {
        id: button
        visible: root.shown
        implicitWidth: visible ? (root.loginEnded ? signInText.implicitWidth : grid.implicitWidth) + 12 : 0
        implicitHeight: 30
        Layout.minimumWidth: implicitWidth
        Layout.maximumWidth: implicitWidth
        Layout.fillHeight: true
        Accessible.name: i18n("Claude usage: %1", root.label)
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

        Text {
            id: signInText
            anchors.centerIn: parent
            visible: root.loginEnded
            text: i18n("Sign in")
            color: ink.foreground
            font.pixelSize: 11
            font.weight: Font.DemiBold
            font.family: "SF Pro Text"
        }

        // two small rows: the 5-hour limit on top, the week below; each a bar, % used, time left
        GridLayout {
            id: grid
            anchors.centerIn: parent
            visible: !root.loginEnded
            columns: 3
            rowSpacing: 0
            columnSpacing: 4
            opacity: root.stale ? 0.6 : 1

            Repeater {
                model: [root.session, root.week]
                delegate: Item {
                    required property var modelData
                    required property int index
                    readonly property int pct: root.usedPercent(modelData)
                    Layout.row: index
                    Layout.column: 0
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
                        visible: root.usage !== null
                    }
                }
            }
            Repeater {
                model: [root.session, root.week]
                delegate: Text {
                    required property var modelData
                    required property int index
                    readonly property int pct: root.usedPercent(modelData)
                    Layout.row: index
                    Layout.column: 1
                    Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
                    text: root.usage === null ? "…" : pct + "%"
                    color: root.tone(pct, ink.foreground)
                    font.pixelSize: 9
                    font.weight: Font.DemiBold
                    font.family: "SF Pro Text"
                    font.features: { "tnum": 1 }
                }
            }
            Repeater {
                model: [root.session, root.week]
                delegate: Text {
                    required property var modelData
                    required property int index
                    Layout.row: index
                    Layout.column: 2
                    Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
                    text: root.timeLeft(modelData)
                    color: ink.foreground
                    opacity: 0.75
                    font.pixelSize: 9
                    font.weight: Font.Medium
                    font.family: "SF Pro Text"
                    font.features: { "tnum": 1 }
                }
            }
        }
        MouseArea {
            id: pointer
            anchors.fill: parent
            hoverEnabled: true
            onClicked: root.loginEnded ? root.signIn() : root.check(true)
        }
    }
}

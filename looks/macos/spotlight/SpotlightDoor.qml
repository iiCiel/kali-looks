// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: KRunner's window is built into its program, but its list of results comes
// from the Milou module. KRunner gets this look's copy of that module (mac-details.py),
// whose list carries this: once KRunner's window is up, Spotlight.qml takes its place.
import QtQuick

Item {
    id: door
    required property Item list
    property Item krunner: null
    property Item spotlight: null

    function open(): void {
        let item = list;
        while (item && (item.runnerWindow === undefined || item.runnerWindow === null)) item = item.parent;
        if (!item || item.isSpotlight) return;
        const made = Qt.createComponent("Spotlight.qml");
        if (made.status !== Component.Ready) {
            console.warn("kali-looks: Spotlight: " + made.errorString()); // KRunner's own window stays
            return;
        }
        krunner = item;
        spotlight = made.createObject(null, {runnerWindow: item.runnerWindow});
        item.runnerWindow.mainItem = spotlight;
        spotlight.fit();
    }
    Component.onCompleted: Qt.callLater(open)

    // KRunner's D-Bus calls (search for this, only that runner) land on its own window
    Connections {
        target: door.krunner
        function onQueryChanged() {
            if (door.krunner.query !== "" && door.krunner.runnerWindow.visible) door.spotlight.query = door.krunner.query;
        }
        function onSingleRunnerChanged() { door.spotlight.singleRunner = door.krunner.singleRunner; }
    }
}

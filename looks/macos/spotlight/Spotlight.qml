/*
    SPDX-FileCopyrightText: 2014 Marco Martin <mart@kde.org>
    SPDX-License-Identifier: GPL-2.0-or-later

    kali-looks: Spotlight as in macOS 26 Tahoe, in place of KRunner's window (this look
    only; mac-details.py puts it there, SpotlightDoor.qml swaps it in). KRunner still does the searching: apps, files, settings,
    math, conversions, open windows. Large type, the first result finishing your words,
    filters under the field, results as icon, name and details; and Spotlight's four
    places: Applications (Ctrl+1), Files (Ctrl+2), Actions (Ctrl+3) and Clipboard (Ctrl+4).
    Sizes from a real Tahoe screenshot (1470 points wide).
*/
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.milou as Milou
import org.kde.plasma.plasma5support as P5Support

Item {
    id: root

    readonly property bool isSpotlight: true
    required property var runnerWindow
    property string query
    property string singleRunner
    property string mode: ""          // "" everything, "files", "actions"
    property string filter: ""        // a category picked under the field
    property string priorSearch: ""
    property alias runnerManager: results.runnerManager

    readonly property color ink: Kirigami.Theme.textColor
    readonly property color faint: Qt.alpha(ink, 0.5)
    readonly property int rowHeight: 57
    readonly property var shownActions: {
        const words = query.toLowerCase().split(/\s+/).filter(w => w !== "");
        return actions.filter(a => words.every(w => a.name.toLowerCase().includes(w)));
    }
    readonly property bool listing: mode === "actions" ? shownActions.length > 0 : query !== "" && results.count > 0
    readonly property var categories: {
        const seen = [];
        for (let i = 0; i < results.count; ++i) {
            const c = String(results.getCategoryName(i) || "");
            if (c !== "" && seen.indexOf(c) < 0) seen.push(c);
        }
        return seen.slice(0, 4);
    }
    readonly property var places: [
        {name: i18n("Applications"), icon: "view-app-grid-symbolic", key: "1"},
        {name: i18n("Files"), icon: "folder-symbolic", key: "2"},
        {name: i18n("Actions"), icon: "layer-visible-on", key: "3"},
        {name: i18n("Clipboard"), icon: "edit-paste-symbolic", key: "4"}
    ]
    readonly property var actions: [
        {name: i18n("New Finder Window"), app: "Finder", icon: "system-file-manager", run: "dolphin --new-window"},
        {name: i18n("New Terminal Window"), app: "Terminal", icon: "utilities-terminal", run: "konsole"},
        {name: i18n("Take Screenshot"), app: "Screenshot", icon: "spectacle", run: "spectacle"},
        {name: i18n("Record Screen"), app: "Screenshot", icon: "spectacle", run: "spectacle --record screen"},
        {name: i18n("Empty Trash"), app: "Finder", icon: "user-trash-full", run: "kali-looks-empty-trash"},
        {name: i18n("Force Quit an App"), app: "System", icon: "process-stop", run: "kali-looks-force-quit"},
        {name: i18n("Show Mission Control"), app: "System", icon: "preferences-desktop-virtual", run: "qdbus6 org.kde.kglobalaccel /component/kwin invokeShortcut 'Mission Control'"},
        {name: i18n("Change Desktop Look"), app: "Desktop Look", icon: "preferences-desktop-theme", run: "kali-looks-look-picker"},
        {name: i18n("Open System Settings"), app: "System Settings", icon: "preferences-system", run: "systemsettings"},
        {name: i18n("Lock Screen"), app: "System", icon: "system-lock-screen", run: "loginctl lock-session"},
        {name: i18n("Sleep"), app: "System", icon: "system-suspend", run: "systemctl suspend"},
        {name: i18n("Log Out"), app: "System", icon: "system-log-out", run: "qdbus6 org.kde.LogoutPrompt /LogoutPrompt promptLogout"},
        {name: i18n("Restart"), app: "System", icon: "system-reboot", run: "qdbus6 org.kde.LogoutPrompt /LogoutPrompt promptReboot"},
        {name: i18n("Shut Down"), app: "System", icon: "system-shutdown", run: "qdbus6 org.kde.LogoutPrompt /LogoutPrompt promptShutDown"}
    ]

    implicitWidth: 640
    implicitHeight: 52 + (chips.visible ? 42 : 0) + (listing ? Math.min(listHeight, rowHeight * 6.4) + 10 : 0)
    readonly property real listHeight: mode === "actions" ? shownActions.length * rowHeight : results.contentHeight

    function start(command: string): void {
        runnerWindow.visible = false;
        launch.connectSource("systemd-run --user --quiet --collect --setenv=PATH=\"$HOME/.local/bin:$PATH\" -- sh -c '" + command + "'");
    }
    function goTo(place: int): void {
        if (place === 0) start("dbus-send --session --type=method_call --dest=org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu");
        else if (place === 3) start("$HOME/.local/bin/mac-tahoe-clipboard");
        else {
            mode = place === 1 ? "files" : "actions";
            singleRunner = place === 1 ? "kali-looks-files" : "";
            actionList.currentIndex = 0;
            field.forceActiveFocus();
        }
    }
    function leavePlace(): void { mode = ""; singleRunner = ""; }
    function runCurrent(event): void {
        if (mode === "actions") {
            if (shownActions[actionList.currentIndex]) start(shownActions[actionList.currentIndex].run);
        } else if (query === "") {
            runnerWindow.visible = false;
        } else {
            results.runCurrentIndex(event);
        }
    }

    P5Support.DataSource {
        id: launch
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }

    // the window follows this item's size
    function fit(): void {
        runnerWindow.width = implicitWidth + runnerWindow.leftPadding + runnerWindow.rightPadding;
        runnerWindow.height = implicitHeight + runnerWindow.topPadding + runnerWindow.bottomPadding;
    }
    onImplicitHeightChanged: fit()
    // historyBehavior 0 is KRunner's "Disabled"
    Component.onCompleted: { runnerManager.historyEnabled = runnerWindow.historyBehavior !== 0; fit(); }
    onQueryChanged: { field.text = query; filter = ""; }
    onFilterChanged: if (filter !== "") results.currentIndex = Math.max(0, [...Array(results.count).keys()].find(i => results.getCategoryName(i) === filter) ?? 0)

    Connections {
        target: root.runnerWindow
        function onHistoryBehaviorChanged() {
            root.runnerManager.historyEnabled = root.runnerWindow.historyBehavior !== 0;
        }
        function onActivityChanged(activity) {
            if (activity) root.runnerManager.setHistoryEnvironmentIdentifier(activity);
        }
        function onVisibleChanged() {
            if (root.runnerWindow.visible) {
                field.forceActiveFocus();
                // Spotlight keeps your last search, selected, so typing replaces it
                if (root.runnerWindow.retainPriorSearch && !root.query && root.priorSearch) {
                    field.text = root.priorSearch;
                    field.selectAll();
                }
            } else {
                root.priorSearch = root.mode === "" ? root.query : "";
                root.leavePlace();
                root.query = "";
            }
        }
    }

    // ---- the field ----
    Kirigami.Icon {
        id: glass
        // the theme's symbols leave a wide margin in their box
        x: 6
        y: 8
        width: 36
        height: 36
        roundToIconSize: false
        source: root.mode === "files" ? "folder-symbolic" : root.mode === "actions" ? "layer-visible-on" : "search"
        isMask: true
        color: Qt.alpha(root.ink, 0.75)
    }
    TextInput {
        id: field
        x: 50
        width: (idle.visible ? idle.x : top.x) - x - 10
        height: 52
        verticalAlignment: TextInput.AlignVCenter
        clip: true
        color: root.ink
        selectionColor: Qt.alpha(Kirigami.Theme.highlightColor, 0.45)
        selectedTextColor: root.ink
        font.pixelSize: 24
        font.weight: Font.Normal
        focus: true
        Accessible.role: Accessible.EditableText
        Accessible.name: placeholder.text
        onTextChanged: root.query = text

        Text {
            id: placeholder
            visible: field.text === ""
            anchors.fill: parent
            verticalAlignment: Text.AlignVCenter
            font: field.font
            color: Qt.alpha(root.ink, 0.4)
            text: root.mode === "files" ? i18n("Files") : root.mode === "actions" ? i18n("Actions") : i18n("Spotlight Search")
        }
        // "Beach — 26-Tahoe-Beach-Dusk.png": what Return will open
        Rectangle {
            readonly property string best: root.mode === "actions" ? (root.shownActions[actionList.currentIndex]?.name ?? "")
                : (results.currentItem?.title ?? "")
            visible: root.listing && field.text !== "" && best !== "" && x < field.width - 60
            x: field.contentWidth + 4
            anchors.verticalCenter: parent.verticalCenter
            width: Math.min(hint.implicitWidth + 16, field.width - x)
            height: 30
            radius: 8
            color: Qt.alpha(Kirigami.Theme.backgroundColor, 0.45)
            Text {
                id: hint
                anchors.fill: parent
                anchors.margins: 8
                verticalAlignment: Text.AlignVCenter
                text: "—  " + parent.best
                font.pixelSize: 15
                color: Qt.alpha(root.ink, 0.45)
                elide: Text.ElideRight
                textFormat: Text.PlainText
            }
        }

        Keys.onPressed: event => {
            const command = event.modifiers & (Qt.MetaModifier | Qt.ControlModifier | Qt.AltModifier);
            if (command && event.key >= Qt.Key_1 && event.key <= Qt.Key_4) {
                root.goTo(event.key - Qt.Key_1);
                event.accepted = true;
            } else if (event.key === Qt.Key_Backspace && field.text === "" && root.mode !== "") {
                root.leavePlace();
                event.accepted = true;
            } else if (root.mode === "actions") {
                if (event.key === Qt.Key_Down) { actionList.incrementCurrentIndex(); event.accepted = true; }
                if (event.key === Qt.Key_Up) { actionList.decrementCurrentIndex(); event.accepted = true; }
            } else {
                results.navigationKeyHandler(event);
                field.forceActiveFocus();
            }
        }
        Keys.onTabPressed: event => {
            // Tab goes through the filters
            if (root.categories.length < 2) return;
            root.filter = root.categories[(root.categories.indexOf(root.filter) + 1)] ?? "";
        }
        Keys.onReturnPressed: event => root.runCurrent(event)
        Keys.onEnterPressed: event => root.runCurrent(event)
        Keys.onEscapePressed: {
            if (root.mode !== "" && field.text === "") root.leavePlace();
            else if (field.text !== "" && root.mode !== "") field.text = "";
            else root.runnerWindow.visible = false;
        }
    }
    // the app of the chosen result, at the field's right end
    Kirigami.Icon {
        id: top
        x: parent.width - width - 12
        y: 12
        width: 28
        height: 28
        visible: root.listing && root.mode !== "actions"
        source: results.currentItem?.picture ?? ""
        roundToIconSize: false
    }
    // Applications, Files, Actions, Clipboard
    Row {
        id: idle
        visible: field.text === "" && root.mode === ""
        x: parent.width - width - 8
        y: 8
        spacing: 8
        Repeater {
            model: root.places
            Rectangle {
                id: place
                required property int index
                required property var modelData
                width: 36
                height: 36
                radius: 18
                color: Qt.alpha(root.ink, press.containsMouse ? 0.16 : 0.07)
                Accessible.role: Accessible.Button
                Accessible.name: modelData.name
                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: 20
                    height: 20
                    source: place.modelData.icon
                    isMask: true
                    color: Qt.alpha(root.ink, 0.75)
                }
                MouseArea {
                    id: press
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: root.goTo(place.index)
                }
            }
        }
    }

    Rectangle {
        visible: root.listing
        x: 12
        y: 52
        width: parent.width - 24
        height: 1
        color: Qt.alpha(root.ink, 0.12)
    }

    // ---- filters ----
    Row {
        id: chips
        visible: root.listing && root.mode === "" && root.categories.length > 1
        x: 12
        y: 62
        spacing: 8
        Repeater {
            model: chips.visible ? root.categories : []
            Rectangle {
                id: chip
                required property string modelData
                readonly property bool on: root.filter === modelData
                width: (root.width - 24 - 8 * (root.categories.length - 1)) / root.categories.length
                height: 25
                radius: 8
                color: on ? Qt.alpha(root.ink, 0.22) : Qt.alpha(Kirigami.Theme.backgroundColor, chipPress.containsMouse ? 0.75 : 0.5)
                Text {
                    anchors.fill: parent
                    anchors.margins: 6
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    text: chip.modelData
                    color: Qt.alpha(root.ink, chip.on ? 0.9 : 0.5)
                    font.pixelSize: 13
                    elide: Text.ElideRight
                    textFormat: Text.PlainText
                }
                MouseArea {
                    id: chipPress
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: { root.filter = chip.on ? "" : chip.modelData; field.forceActiveFocus(); }
                }
            }
        }
    }

    component Row57: Item {
        id: line
        property string title
        property string details
        property var picture
        property bool current: false
        property string trailing: ""
        signal pointed
        signal picked
        Rectangle {
            visible: line.current
            anchors.fill: parent
            radius: 14
            color: Qt.alpha(root.ink, 0.13)
        }
        Kirigami.Icon {
            x: 10
            anchors.verticalCenter: parent.verticalCenter
            width: 36
            height: 36
            roundToIconSize: false
            source: line.picture
            animated: false
        }
        Text {
            id: heading
            x: 62
            y: line.details !== "" ? 9 : (parent.height - height) / 2
            width: parent.width - x - 14 - end.width
            text: line.title
            color: root.ink
            font.pixelSize: 15
            font.weight: Font.Medium
            elide: Text.ElideRight
            maximumLineCount: 1
            textFormat: Text.PlainText
        }
        Text {
            x: 62
            y: 30
            width: heading.width
            visible: line.details !== ""
            text: line.details
            color: root.faint
            font.pixelSize: 13
            elide: Text.ElideRight
            maximumLineCount: 1
            textFormat: Text.PlainText
        }
        Text {
            id: end
            anchors.right: parent.right
            anchors.rightMargin: 14
            anchors.verticalCenter: parent.verticalCenter
            text: line.trailing
            color: root.faint
            font.pixelSize: 12
        }
        MouseArea {
            anchors.fill: parent
            hoverEnabled: true
            property bool moved: false
            onPositionChanged: { if (moved) line.pointed(); moved = true; }
            onClicked: { line.pointed(); line.picked(); }
        }
    }

    // ---- results ----
    Milou.ResultsView {
        id: results
        visible: root.listing && root.mode !== "actions"
        enabled: visible
        x: 2
        y: chips.visible ? 96 : 58
        width: parent.width - 4
        height: parent.height - y - 2
        clip: true
        boundsBehavior: Flickable.StopAtBounds
        queryString: root.mode === "actions" ? "" : root.query
        queryField: field
        singleRunner: root.singleRunner
        limit: 24
        highlight: null
        section.property: ""
        onActivated: if (!root.runnerWindow.pinned) root.runnerWindow.visible = false
        onUpdateQueryString: (text, cursorPosition) => {
            field.text = text;
            field.cursorPosition = cursorPosition;
            field.forceActiveFocus();
        }
        delegate: Row57 {
            id: result
            required property int index
            required property var model
            required property var actions
            // what Milou's keyboard handling asks of a result
            property int activeAction: -1
            function activateNextAction() { return false; }
            function activatePreviousAction() { return false; }
            function activateLastAction() {}
            readonly property bool shown: root.filter === "" || model.category === root.filter
            width: ListView.view.width
            height: shown ? root.rowHeight : 0
            visible: shown
            current: ListView.isCurrentItem
            title: String(model.display ?? "")
            details: String(model.subtext || model.category || "")
            picture: model.decoration
            Accessible.role: Accessible.ListItem
            Accessible.name: title
            onPointed: results.currentIndex = index
            onPicked: results.runCurrentIndex(null)
        }
    }
    ListView {
        id: actionList
        visible: root.mode === "actions"
        x: 2
        y: 58
        width: parent.width - 4
        height: parent.height - y - 2
        clip: true
        boundsBehavior: Flickable.StopAtBounds
        highlightMoveDuration: 0
        model: root.mode === "actions" ? root.shownActions : []
        delegate: Row57 {
            required property int index
            required property var modelData
            width: ListView.view.width
            height: root.rowHeight
            current: ListView.isCurrentItem
            title: modelData.name
            details: modelData.app
            picture: modelData.icon
            Accessible.role: Accessible.ListItem
            Accessible.name: title
            onPointed: actionList.currentIndex = index
            onPicked: root.start(modelData.run)
        }
    }
}

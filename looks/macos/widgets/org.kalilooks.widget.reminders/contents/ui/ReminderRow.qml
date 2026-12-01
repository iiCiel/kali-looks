// One reminder: a hollow circle (click: complete it) and its title (click: edit it;
// right-click: Delete). The empty row at the end of the list types a new one.
import QtQuick
import org.kde.plasma.extras as PlasmaExtras

Item {
    id: row

    property Item theme
    property bool compact: false
    property bool last: false
    property bool isNew: false
    property string label: ""

    property bool editing: false
    property bool checking: false
    readonly property bool busy: editing || checking

    signal completed()
    signal renamed(string text)
    signal removed()
    signal cancelled()

    readonly property real u: theme ? theme.u : 1
    readonly property real circle: (compact ? 16 : 18) * u
    readonly property real textX: circle + (compact ? 8 : 10) * u

    function edit() {
        input.text = isNew ? "" : label;
        editing = true;
        input.forceActiveFocus();
        input.cursorPosition = input.text.length;
    }
    function finish(keep) {
        if (!editing) return;
        editing = false;
        if (keep) renamed(input.text); else if (isNew) cancelled();
    }

    // the circle ------------------------------------------------------------------
    Item {
        id: dot
        width: row.circle; height: row.circle
        anchors.verticalCenter: parent.verticalCenter
        Rectangle {
            anchors.fill: parent
            radius: width / 2
            color: "transparent"
            border.width: 1.5 * row.u
            border.color: row.checking ? row.theme.tint(row.theme.listColor) : row.theme.ring
            opacity: row.isNew ? 0.6 : 1
        }
        Rectangle {
            anchors.centerIn: parent
            width: parent.width - 7 * row.u; height: width; radius: width / 2
            color: row.theme.tint(row.theme.listColor)
            scale: row.checking ? 1 : 0
            Behavior on scale { NumberAnimation { duration: 160; easing.type: Easing.OutBack } }
        }
        MouseArea {
            anchors.fill: parent
            anchors.margins: -6 * row.u
            enabled: !row.isNew
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                row.checking = !row.checking;
                if (row.checking) doneTimer.restart(); else doneTimer.stop();
            }
        }
        // a moment to change your mind, as on a Mac, then it leaves the list
        Timer { id: doneTimer; interval: 1300; onTriggered: { row.checking = false; row.completed(); } }
    }

    // the title -------------------------------------------------------------------
    Text {
        id: title
        visible: !row.editing
        x: row.textX
        width: row.width - x
        anchors.verticalCenter: parent.verticalCenter
        text: row.label
        font.family: row.theme.textFont
        font.pixelSize: (row.compact ? 12 : 13) * row.u
        color: row.checking ? row.theme.secondary : row.theme.primary
        elide: Text.ElideRight
        maximumLineCount: 1
    }
    TextInput {
        id: input
        visible: row.editing
        x: row.textX
        width: row.width - x
        anchors.verticalCenter: parent.verticalCenter
        font: title.font
        color: row.theme.primary
        selectionColor: row.theme.tint(row.theme.listColor)
        selectedTextColor: "#ffffff"
        clip: true
        Keys.onReturnPressed: row.finish(true)
        Keys.onEnterPressed: row.finish(true)
        Keys.onEscapePressed: row.finish(false)
        onActiveFocusChanged: if (!activeFocus && row.editing) row.finish(true)
        Text {
            visible: !input.text
            text: i18n("New Reminder")
            font: input.font
            color: row.theme.tertiary
        }
    }
    MouseArea {
        x: row.textX
        width: row.width - x
        height: row.height
        enabled: !row.editing
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        cursorShape: Qt.IBeamCursor
        onClicked: (mouse) => {
            if (mouse.button === Qt.RightButton) {
                if (!row.isNew) menu.open(mouse.x + row.textX, mouse.y);
            } else {
                row.edit();
            }
        }
    }

    Rectangle {
        visible: !row.last
        x: row.textX
        width: row.width - x
        height: 1
        anchors.bottom: parent.bottom
        color: row.theme.separator
    }

    PlasmaExtras.Menu {
        id: menu
        visualParent: row
        PlasmaExtras.MenuItem {
            text: i18n("Mark as Completed")
            icon: "checkmark"
            onClicked: { row.checking = true; doneTimer.interval = 350; doneTimer.restart(); }
        }
        PlasmaExtras.MenuItem {
            text: i18n("Edit")
            icon: "edit-rename"
            onClicked: row.edit()
        }
        PlasmaExtras.MenuItem {
            text: i18n("Delete")
            icon: "edit-delete"
            onClicked: row.removed()
        }
    }
}

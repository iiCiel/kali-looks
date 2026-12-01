// "+" for a new reminder, in the list's color.
import QtQuick

Rectangle {
    id: button
    property real u: 1
    property color tint: "#007aff"
    signal clicked()
    width: 22 * u; height: width; radius: width / 2
    color: Qt.rgba(tint.r, tint.g, tint.b, area.pressed ? 0.3 : area.containsMouse ? 0.22 : 0.14)
    Rectangle { anchors.centerIn: parent; width: 10 * button.u; height: 2 * button.u; radius: height / 2; color: button.tint }
    Rectangle { anchors.centerIn: parent; width: 2 * button.u; height: 10 * button.u; radius: width / 2; color: button.tint }
    MouseArea {
        id: area
        anchors.fill: parent
        anchors.margins: -4 * button.u
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: button.clicked()
    }
}

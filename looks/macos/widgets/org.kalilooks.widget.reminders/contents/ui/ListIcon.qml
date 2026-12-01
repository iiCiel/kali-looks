// The list's icon: a colored circle with a list (three dots and lines), as in Reminders.
import QtQuick

Rectangle {
    id: icon
    property real u: 1
    property color glyph: "#ffffff"
    width: 32 * u; height: width; radius: width / 2
    Repeater {
        model: 3
        Item {
            required property int index
            y: (9 + index * 6) * icon.u
            width: icon.width; height: 2.2 * icon.u
            Rectangle { x: 8.5 * icon.u; y: -0.4 * icon.u; width: 3 * icon.u; height: width; radius: width / 2; color: icon.glyph }
            Rectangle { x: 13.5 * icon.u; width: 10 * icon.u; height: 2.2 * icon.u; radius: height / 2; color: icon.glyph }
        }
    }
}

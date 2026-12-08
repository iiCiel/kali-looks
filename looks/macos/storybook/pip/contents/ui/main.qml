// kali-looks Storybook: Pip on the desktop. What he's doing follows the time of day;
// he bobs gently (6 px every 4 s) and says something when you click him. Everything
// rests when Plasma's animations are turned off.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    property int hour: new Date().getHours()
    readonly property string pose: hour < 6 || hour >= 23 ? "sleep"
        : hour < 10 ? "tea" : hour < 17 ? "wave" : hour < 21 ? "read" : "lantern"
    readonly property var lines: ({
        sleep: ["Zzz… Pip is taking a nap.", "Shh. It's very late."],
        tea: ["Good morning! Tea's ready.", "Slow start, big day."],
        wave: ["Hi! One thing at a time.", "You've got this.", "Don't forget a break!"],
        read: ["Good evening. Story time?", "Nice work today."],
        lantern: ["Getting late. Bed soon?", "Pip will keep the light on."]
    })
    readonly property bool still: Kirigami.Units.longDuration === 0

    toolTipMainText: "Pip"
    toolTipSubText: lines[pose][0]

    Timer {
        interval: 60000; running: true; repeat: true
        onTriggered: root.hour = new Date().getHours()
    }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 5
        Layout.minimumHeight: Kirigami.Units.gridUnit * 6
        Layout.preferredWidth: Kirigami.Units.gridUnit * 9
        Layout.preferredHeight: Kirigami.Units.gridUnit * 11

        Item {
            id: stage
            anchors.fill: parent
            anchors.topMargin: bubble.height + 6

            Image {
                id: pip
                source: Qt.resolvedUrl("../images/pip-" + root.pose + ".png")
                width: parent.width
                height: parent.height - 8
                fillMode: Image.PreserveAspectFit
                verticalAlignment: Image.AlignBottom
                smooth: true; mipmap: true
                transformOrigin: Item.Bottom
                // awake: a gentle bob; asleep: slow breathing
                SequentialAnimation on y {
                    running: !root.still && root.pose !== "sleep"
                    loops: Animation.Infinite
                    NumberAnimation { from: 0; to: -6; duration: 2000; easing.type: Easing.InOutSine }
                    NumberAnimation { from: -6; to: 0; duration: 2000; easing.type: Easing.InOutSine }
                }
                SequentialAnimation on scale {
                    running: !root.still && root.pose === "sleep"
                    loops: Animation.Infinite
                    NumberAnimation { from: 1; to: 1.03; duration: 2600; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 1.03; to: 1; duration: 2600; easing.type: Easing.InOutSine }
                }
            }

            MouseArea {
                anchors.fill: pip
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    const l = root.lines[root.pose];
                    bubbleText.text = l[Math.floor(Math.random() * l.length)];
                    bubble.opacity = 1;
                    hide.restart();
                }
            }
        }

        Rectangle {
            id: bubble
            anchors.horizontalCenter: parent.horizontalCenter
            width: Math.min(parent.width + 60, bubbleText.implicitWidth + 28)
            height: bubbleText.implicitHeight + 16
            radius: height / 2
            color: "#FFFBF4"
            border.color: "#EADCC8"
            border.width: 1.5
            opacity: 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: root.still ? 0 : 250 } }
            Text {
                id: bubbleText
                anchors.centerIn: parent
                font.family: "Fredoka"
                font.weight: Font.DemiBold
                font.pixelSize: 14
                color: "#3B2763"
            }
            Timer { id: hide; interval: 4000; onTriggered: bubble.opacity = 0 }
        }
    }
}

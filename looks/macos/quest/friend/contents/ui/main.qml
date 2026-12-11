// kali-looks Pixel Quest: a friend on the desktop: Sir Clank the knight or Jelly the slime
// (right-click to switch). What they're doing follows the time of day: tea in the morning,
// a wave by day, a book in the evening, a lantern late, asleep at night. They bob gently
// (6 px every 4 s) and say something when you click them. Everything rests when Plasma's
// animations are turned off.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property string friend: Plasmoid.configuration.friend === "jelly" ? "jelly" : "clank"
    readonly property string friendName: friend === "jelly" ? "Jelly" : "Sir Clank"
    property int hour: new Date().getHours()
    readonly property string pose: hour < 6 || hour >= 23 ? "sleep"
        : hour < 10 ? "tea" : hour < 17 ? "wave" : hour < 21 ? "read" : "lantern"
    readonly property var lines: ({
        sleep: ["Zzz… %1 is resting at the inn.", "Shh. The party's asleep."],
        tea: ["Good morning, hero! Quest log's ready.", "New day, new quest."],
        wave: ["Onward! One quest at a time.", "You've got this, hero.", "Rest at a save point now and then!"],
        read: ["Good evening. Checking the map?", "Quest progress: excellent."],
        lantern: ["Getting late. Rest at the inn?", "%1 will keep watch."]
    })
    readonly property bool still: Kirigami.Units.longDuration === 0

    function say(i) { return root.lines[root.pose][i].replace("%1", root.friendName); }

    toolTipMainText: friendName
    toolTipSubText: say(0)

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Sir Clank the knight")
            icon.name: root.friend === "clank" ? "checkmark" : ""
            onTriggered: Plasmoid.configuration.friend = "clank"
        },
        PlasmaCore.Action {
            text: i18n("Jelly the slime")
            icon.name: root.friend === "jelly" ? "checkmark" : ""
            onTriggered: Plasmoid.configuration.friend = "jelly"
        }
    ]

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
                id: pic
                source: Qt.resolvedUrl("../images/" + root.friend + "-" + root.pose + ".png")
                width: parent.width
                height: parent.height - 8
                fillMode: Image.PreserveAspectFit
                verticalAlignment: Image.AlignBottom
                smooth: false; mipmap: false   // crisp pixels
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
                anchors.fill: pic
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    const l = root.lines[root.pose];
                    bubbleText.text = root.say(Math.floor(Math.random() * l.length));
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
            radius: 3                 // an RPG dialog box
            color: "#FBF6E8"
            border.color: "#1E2140"
            border.width: 3
            opacity: 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: root.still ? 0 : 250 } }
            Text {
                id: bubbleText
                anchors.centerIn: parent
                font.family: "Pixelify Sans"
                font.weight: Font.DemiBold
                font.pixelSize: 14
                color: "#1E2140"
            }
            Timer { id: hide; interval: 4000; onTriggered: bubble.opacity = 0 }
        }
    }
}

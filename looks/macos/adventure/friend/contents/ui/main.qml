// kali-looks Adventure Tale: a friend on the desktop: Juniper the fox explorer or Ember the
// little dragon (right-click to switch). What they're doing follows the time of day: cocoa in
// the morning, a wave by day, a map in the evening, a lantern late, asleep at night. They bob gently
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

    readonly property string friend: Plasmoid.configuration.friend === "ember" ? "ember" : "juniper"
    readonly property string friendName: friend === "ember" ? "Ember" : "Juniper"
    property int hour: new Date().getHours()
    readonly property string pose: hour < 6 || hour >= 23 ? "sleep"
        : hour < 10 ? "tea" : hour < 17 ? "wave" : hour < 21 ? "read" : "lantern"
    readonly property var lines: ({
        sleep: ["Zzz… %1 is camping for the night.", "Shh. The stars are out."],
        tea: ["Good morning, explorer! Cocoa's ready.", "New day, new map."],
        wave: ["Onward! One step at a time.", "Every quest starts small.", "Rest by the fire now and then!"],
        read: ["Good evening. Where to tomorrow?", "A fine day's journey."],
        lantern: ["Getting late. Make camp soon?", "%1 will keep the lantern lit."]
    })
    readonly property bool still: Kirigami.Units.longDuration === 0

    function say(i) { return root.lines[root.pose][i].replace("%1", root.friendName); }

    toolTipMainText: friendName
    toolTipSubText: say(0)

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Juniper the fox explorer")
            icon.name: root.friend === "juniper" ? "checkmark" : ""
            onTriggered: Plasmoid.configuration.friend = "juniper"
        },
        PlasmaCore.Action {
            text: i18n("Ember the little dragon")
            icon.name: root.friend === "ember" ? "checkmark" : ""
            onTriggered: Plasmoid.configuration.friend = "ember"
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
            radius: height / 2
            color: "#FBF4E2"
            border.color: "#D9C49A"
            border.width: 1.5
            opacity: 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: root.still ? 0 : 250 } }
            Text {
                id: bubbleText
                anchors.centerIn: parent
                font.family: "Alegreya Sans"
                font.weight: Font.Bold
                font.pixelSize: 15
                color: "#3A2A1A"
            }
            Timer { id: hide; interval: 4000; onTriggered: bubble.opacity = 0 }
        }
    }
}

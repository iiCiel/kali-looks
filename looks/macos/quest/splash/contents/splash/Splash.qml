// kali-looks Pixel Quest: the start-up splash. Sir Clank, a greeting for the time of day,
// and five dots that fill in as the desktop starts.
import QtQuick

Rectangle {
    id: root
    color: "#1B1F4B"
    property int stage

    readonly property int hour: new Date().getHours()
    readonly property string pose: hour < 5 || hour >= 23 ? "sleep"
        : hour < 11 ? "tea" : hour < 19 ? "wave" : "lantern"
    readonly property string greeting: hour < 5 ? "Night watch, hero?"
        : hour < 12 ? "Good morning, hero!" : hour < 18 ? "Good afternoon, hero!" : "Good evening, hero!"

    Image {
        anchors.fill: parent
        source: "images/paper.jpg"
        fillMode: Image.Tile
        opacity: 0.25
    }

    Item {
        id: content
        anchors.centerIn: parent
        width: 420
        height: 320
        opacity: 0
        Component.onCompleted: opacity = 1
        Behavior on opacity { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } }

        Item {
            id: pipBox
            width: 190; height: 200
            anchors.horizontalCenter: parent.horizontalCenter
            Image {
                id: pip
                source: "images/clank-" + root.pose + ".png"
                width: parent.width; height: parent.height
                fillMode: Image.PreserveAspectFit
                smooth: false; mipmap: false
                SequentialAnimation on y {
                    loops: Animation.Infinite
                    NumberAnimation { from: 6; to: 0; duration: 1400; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 0; to: 6; duration: 1400; easing.type: Easing.InOutSine }
                }
            }
        }

        Text {
            id: hello
            anchors.top: pipBox.bottom
            anchors.topMargin: 22
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.greeting
            font.family: "Silkscreen"
            font.weight: Font.DemiBold
            font.pixelSize: 28
            color: "#F4F1E6"
        }

        Row {
            anchors.top: hello.bottom
            anchors.topMargin: 22
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 12
            Repeater {
                model: 5
                Rectangle {
                    width: 12; height: 12; radius: 0   // square pixels
                    color: index < root.stage ? "#F4C430" : "#2A3070"
                    border.color: "#4650A0"
                    border.width: index < root.stage ? 0 : 1
                    scale: index === root.stage - 1 ? 1.25 : 1
                    Behavior on color { ColorAnimation { duration: 350 } }
                    Behavior on scale { NumberAnimation { duration: 350; easing.type: Easing.OutBack } }
                }
            }
        }
    }
}

// kali-looks Seasons: the start-up splash. Hazel, a greeting for the time of day,
// and five dots that fill in as the desktop starts.
import QtQuick

Rectangle {
    id: root
    color: "#F8F1E4"
    property int stage

    readonly property int hour: new Date().getHours()
    readonly property string pose: hour < 5 || hour >= 23 ? "sleep"
        : hour < 11 ? "tea" : hour < 19 ? "wave" : "lantern"
    readonly property string greeting: hour < 5 ? "Up late? Hazel's here too."
        : (hour < 12 ? "Good morning! " : hour < 18 ? "Good afternoon! " : "Good evening! ")
          + ["Snowy day.", "Snowy day.", "Spring is here.", "Spring is here.", "Spring is here.",
             "Summer days.", "Summer days.", "Summer days.", "Autumn leaves.", "Autumn leaves.",
             "Autumn leaves.", "Snowy day."][new Date().getMonth()]

    Image {
        anchors.fill: parent
        source: "images/paper.jpg"
        fillMode: Image.Tile
        opacity: 0.85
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
                source: "images/hazel-" + root.pose + ".png"
                width: parent.width; height: parent.height
                fillMode: Image.PreserveAspectFit
                smooth: true; mipmap: true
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
            font.family: "Lora"
            font.weight: Font.DemiBold
            font.pixelSize: 34
            color: "#3B2F24"
        }

        Row {
            anchors.top: hello.bottom
            anchors.topMargin: 22
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 12
            Repeater {
                model: 5
                Rectangle {
                    width: 12; height: 12; radius: 6
                    color: index < root.stage ? "#B5562E" : "#F0E2D2"
                    border.color: "#E0C9AE"
                    border.width: index < root.stage ? 0 : 1
                    scale: index === root.stage - 1 ? 1.25 : 1
                    Behavior on color { ColorAnimation { duration: 350 } }
                    Behavior on scale { NumberAnimation { duration: 350; easing.type: Easing.OutBack } }
                }
            }
        }
    }
}

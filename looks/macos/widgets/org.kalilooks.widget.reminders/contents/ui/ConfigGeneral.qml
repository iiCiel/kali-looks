import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_listName: listName.text
    property string cfg_listColor
    property string cfg_widgetSize

    readonly property var colors: [
        ["red", "#ff3b30"], ["orange", "#ff9500"], ["yellow", "#ffcc00"], ["green", "#34c759"],
        ["blue", "#007aff"], ["purple", "#af52de"], ["brown", "#a2845e"], ["gray", "#8e8e93"],
        ["plum", "#6b4fa0"]
    ]

    Kirigami.FormLayout {
        QQC2.TextField {
            id: listName
            Kirigami.FormData.label: i18n("List:")
            placeholderText: i18n("Reminders")
        }
        RowLayout {
            Kirigami.FormData.label: i18n("Color:")
            spacing: 8
            Repeater {
                model: colors
                delegate: Rectangle {
                    required property var modelData
                    width: 22; height: 22; radius: 11
                    color: modelData[1]
                    border.width: cfg_listColor === modelData[0] ? 3 : 0
                    border.color: Kirigami.Theme.highlightColor
                    MouseArea { anchors.fill: parent; onClicked: cfg_listColor = parent.modelData[0] }
                }
            }
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 22
            wrapMode: Text.Wrap
            opacity: 0.7
            text: i18n("Every Reminders widget showing the same list shares its reminders. They're kept in ~/.local/share/kali-looks/reminders.json, so removing the widget doesn't lose them.")
        }
    }
}

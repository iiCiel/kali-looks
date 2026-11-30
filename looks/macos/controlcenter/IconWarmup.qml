// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: the Control Center's first open after login took most of a second. In
// plasmashell, Kirigami asks the icon theme about every symbol it draws (wifi, sun,
// chevron...), and each name the theme doesn't have costs ~30 ms of searching on the
// first try (cached after). So a few seconds after Plasma starts, look them up here,
// one at a time, in invisible 1 px icons in the menu bar: the panel then opens at once.
// The icons stay, so after an icon theme change Kirigami looks them up again here too.
import QtQuick
import Qt.labs.folderlistmodel
import org.kde.kirigami as Kirigami
Item {
    id: warmup
    width: 1; height: 1
    opacity: 0
    enabled: false
    property int count: 0
    FolderListModel {
        id: symbols
        folder: Qt.resolvedUrl("symbols")
        nameFilters: ["*.svg"]
        showDirs: false
    }
    Timer {
        // start once Plasma has settled, then one icon every 150 ms
        interval: warmup.count === 0 ? 4000 : 150
        repeat: true
        running: symbols.status === FolderListModel.Ready && warmup.count < symbols.count
        onTriggered: warmup.count++
    }
    Repeater {
        model: warmup.count
        Kirigami.Icon {
            required property int index
            width: 1; height: 1
            source: symbols.get(index, "fileUrl")
        }
    }
}

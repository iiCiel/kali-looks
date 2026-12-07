// SPDX-License-Identifier: GPL-3.0-or-later
// kali-looks: Night Shift as a Control Center control, one click on or off, like the
// controls macOS Tahoe lets you add with Edit Controls. It's KWin's Night Light: the same
// setting as Display > Night Shift and System Settings > Night Light.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasma5support as Support
ControlTile {
    id: tile
    property bool on: false
    Layout.fillWidth: false; Layout.preferredWidth: 63; Layout.minimumWidth: 0; Layout.preferredHeight: 63; padding: 0
    contentItem: ControlAction {
        objectName: "nightShiftControl"
        // right-click or press and hold: System Settings > Night Light
        settingsPage: "kcm_nightlight"
        text: i18n("Night Shift")
        symbol: Qt.resolvedUrl("symbols/mttkde-control-nightshift.svg")
        compact: true; symbolSize: 26
        // On: a white circle with an orange glyph, as Night Shift's warm colour
        activeSymbolColor: "#ff9500"
        active: tile.on
        onClicked: { tile.on = !tile.on; nightLight.set(tile.on); }
    }
    // Read the setting each time the Control Center opens (it can change elsewhere).
    readonly property bool shown: !!Window.window && Window.window.visible
    onShownChanged: if (shown) nightLight.connectSource(nightLight.query)
    Support.DataSource {
        id: nightLight
        engine: "executable"
        readonly property string query: "kreadconfig6 --file kwinrc --group NightColor --key Active --default false"
        readonly property string write: "kwriteconfig6 --notify --file kwinrc --group NightColor "
        function set(on) {
            connectSource(on ? write + "--key Mode Constant && " + write + "--key Active true"
                             : write + "--key Active false");
        }
        onNewData: (source, data) => {
            if (source === query) tile.on = data.stdout.trim() === "true";
            disconnectSource(source);
        }
        Component.onCompleted: connectSource(query)
    }
}

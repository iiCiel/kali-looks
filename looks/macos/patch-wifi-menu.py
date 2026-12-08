#!/usr/bin/env python3
"""kali-looks: the Wi-Fi menu bar item and Wi-Fi menu, closer to a Mac.

- The menu bar icon shows the signal: three arcs lit by strength, unlit ones faded (as on
  a Mac), all faded while Wi-Fi is on but not connected, crossed out when Wi-Fi is off.
  It always showed full bars, even with no Wi-Fi in use.
- On Ethernet the icon is the "<...>" Ethernet glyph instead of Wi-Fi bars.
- Right-click a known network in the Wi-Fi menu: Forget This Network (all its saved
  profiles; System Settings asks for your password when the profile is system-wide),
  and Network Settings...
- No second divider line under the Wi-Fi switch when there's no wired connection.

Run after patch-controlcenter-wifi-names.py (it uses keptPath and savedWifi). Patches
the Tahoe Shell's source before it's built, or the installed plasmoids folder
(~/.local/share/plasma/plasmoids); safe to run again.

  patch-wifi-menu.py <macos-tahoe source tree | installed plasmoids folder>
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC_PLASMOIDS = "src/offline/plasmoids"
CC = "org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"
WIFI = "org.kde.mac-tahoe-liquid-kde.wifi/contents/ui"
SYMBOLS = ["mttkde-control-wifi-0.svg", "mttkde-control-wifi-1.svg", "mttkde-control-wifi-2.svg",
           "mttkde-control-wifi-alert.svg", "mttkde-control-ethernet-bar.svg"]

WIFI_SYMBOL_OLD = '''        symbol: network.wirelessEnabled ? (connection.connectionIcon.indexOf("wireless") >= 0 ? connection.connectionIcon : "network-wireless") : "network-wireless-offline"
'''
WIFI_SYMBOL_V1 = '''        // kali-looks: signal bars as on a Mac (unlit arcs faded), Ethernet's "<...>" on a cable
        symbol: {
            const icon = connection.connectionIcon || "";
            if (/^network-wired/.test(icon) && !/disconnected/.test(icon)) return "kali-ethernet";
            if (!network.wirelessEnabled) return "network-wireless-offline";
            const level = /^network-wireless-(\\d+)/.exec(icon);
            if (level) return Number(level[1]) >= 55 ? "network-wireless" : Number(level[1]) >= 30 ? "kali-wifi-2" : "kali-wifi-1";
            return "kali-wifi-0";
        }
'''
WIFI_SYMBOL_NEW = '''        // kali-looks: signal bars as on a Mac (unlit arcs faded), Ethernet's "<...>" on a cable,
        // and faded bars with "!" when joined but with no internet (Plasma's "-limited")
        symbol: {
            const icon = connection.connectionIcon || "";
            if (/^network-wired/.test(icon) && !/disconnected/.test(icon)) return "kali-ethernet";
            if (!network.wirelessEnabled) return "network-wireless-offline";
            const level = /^network-wireless-(\\d+)/.exec(icon);
            if (level && /-limited/.test(icon)) return "kali-wifi-alert";
            if (level) return Number(level[1]) >= 55 ? "network-wireless" : Number(level[1]) >= 30 ? "kali-wifi-2" : "kali-wifi-1";
            return "kali-wifi-0";
        }
'''

STYLE_OLD = '''    var names = {"mac-menu-chevron":"notification-options",'''
STYLE_V1 = '''    var names = {"kali-wifi-0":"wifi-0", "kali-wifi-1":"wifi-1", "kali-wifi-2":"wifi-2", "kali-ethernet":"ethernet-bar", "mac-menu-chevron":"notification-options",'''
STYLE_NEW = '''    var names = {"kali-wifi-0":"wifi-0", "kali-wifi-1":"wifi-1", "kali-wifi-2":"wifi-2", "kali-wifi-alert":"wifi-alert", "kali-ethernet":"ethernet-bar", "mac-menu-chevron":"notification-options",'''

FORGET_FN_OLD = '''    function keptPath(ssid) {'''
FORGET_FN_NEW = '''    // kali-looks: Forget This Network: every saved profile of that network
    function forget(ssid) {
        error = "";
        for (let i = 0; i < savedWifi.count; ++i) {
            const c = savedWifi.objectAt(i);
            if (c && c.ssid === ssid && c.path) handler.removeConnection(c.path);
        }
    }
    function keptPath(ssid) {'''

ROW_OLD = '''                delegate: StatusMenuRow {
                    objectName: "networkRow"
                    required property var model
'''
ROW_NEW = '''                delegate: StatusMenuRow {
                    id: knownRow
                    objectName: "networkRow"
                    required property var model
                    // kali-looks: right-click a known network: Forget This Network, as on a Mac
                    MouseArea {
                        anchors.fill: parent
                        acceptedButtons: Qt.RightButton
                        onClicked: networkOptions.openRelative()
                    }
                    MacOptionsMenu {
                        id: networkOptions
                        anchorItem: knownRow
                        // the screen this menu is on (it kept to another screen otherwise)
                        availableGeometry: () => Qt.rect(knownRow.Screen.virtualX, knownRow.Screen.virtualY, knownRow.Screen.width, knownRow.Screen.height)
                        preferredWidth: 184
                        fitContents: true
                        actions: [forgetAction, settingsAction]
                        property QtObject forgetAction: PlasmaExtras.MenuItem {
                            text: i18n("Forget This Network")
                            onClicked: view.forget(knownRow.model.Ssid || knownRow.model.Name || "")
                        }
                        property QtObject settingsAction: PlasmaExtras.MenuItem {
                            text: i18n("Network Settings…")
                            onClicked: settingsOpener.connectSource("$HOME/.local/bin/kali-looks-settings kcm_networkmanagement >/dev/null 2>&1")
                        }
                    }
'''

IMPORT_OLD = "import org.kde.plasma.networkmanagement as Network\n"
IMPORT_NEW = ("import org.kde.plasma.networkmanagement as Network\n"
              "import org.kde.plasma.extras as PlasmaExtras // kali-looks: wifi menu\n"
              "import org.kde.plasma.plasma5support as P5Support // kali-looks: wifi menu\n")

OPENER_OLD = "    Network.NetworkModel { id: networks }\n"
OPENER_NEW = ("    Network.NetworkModel { id: networks }\n"
              "    // kali-looks: wifi menu (Network Settings…)\n"
              "    P5Support.DataSource { id: settingsOpener; engine: \"executable\"; onNewData: (source, data) => disconnectSource(source) }\n")

DIVIDER_OLD = "    StatusMenuDivider { visible: networkScroll.visible }\n"
DIVIDER_NEW = ("    // kali-looks: only under wired rows; without any, a second line sat under the first\n"
               "    StatusMenuDivider { visible: networkScroll.visible && (() => { for (let i = 0; i < wiredRepeater.count; ++i)"
               " if (wiredRepeater.itemAt(i)?.visible) return true; return false; })() }\n")

EDITS = [
    (WIFI + "/main.qml", WIFI_SYMBOL_OLD, WIFI_SYMBOL_NEW),
    (CC + "/ControlStyle.js", STYLE_OLD, STYLE_NEW),
    (CC + "/WifiView.qml", IMPORT_OLD, IMPORT_NEW),
    (CC + "/WifiView.qml", OPENER_OLD, OPENER_NEW),
    (CC + "/WifiView.qml", FORGET_FN_OLD, FORGET_FN_NEW),
    (CC + "/WifiView.qml", ROW_OLD, ROW_NEW),
    (CC + "/WifiView.qml", DIVIDER_OLD, DIVIDER_NEW),
]


UPGRADES = [(WIFI_SYMBOL_V1, WIFI_SYMBOL_NEW), (STYLE_V1, STYLE_NEW)]


def applied(new, s):
    """forget() goes in once: going by its whole text would add it again whenever what
    follows it changes, which broke the Wi-Fi menu ("Duplicate method name")."""
    return new == FORGET_FN_NEW and "    function forget(ssid) {" in s


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    root = base / SRC_PLASMOIDS if (base / SRC_PLASMOIDS).is_dir() else base
    texts = {}
    for rel, old, new in EDITS:
        s = texts.setdefault(rel, (root / rel).read_text())
        for earlier, now in UPGRADES:  # copies patched by an earlier version of this script
            s = s.replace(earlier, now)
        texts[rel] = s
        if new not in s and old not in s and not applied(new, s):
            sys.exit(f"wifi menu: {rel} changed upstream; not patched")
    patched = already = 0
    for rel, old, new in EDITS:
        s = texts[rel]
        if new in s or applied(new, s):
            already += 1
        else:
            texts[rel] = s.replace(old, new, 1)
            patched += 1
    for rel, s in texts.items():
        if (root / rel).read_text() != s:
            (root / rel).write_text(s)
    for name in SYMBOLS:
        dst = root / CC / "symbols" / name
        src = HERE / "controlcenter" / name
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dst)
    print(f"wifi menu: {patched} edits made, {already} already in place")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""kali-looks: Wi-Fi in the Control Center lists networks by their name, once each, as on a Mac.

Plasma keeps a saved profile per way you've joined a network, and names a second one for
the same network "<name> 1" (UA-Secure and UA-Secure 1: one WPA2, one WPA3). The Control
Center listed profiles, by profile name: the same network twice, and the connected one
as "UA-Secure 1". Now each row and the Wi-Fi control show the network's own name (SSID),
and a network with several saved profiles shows once: the one in use, or else the one
used last. Patches the Control Center's source before it's built, or an installed copy;
safe to run again.

  patch-controlcenter-wifi-names.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"

KEPT = '''    Network.AppletProxyModel { id: available; sourceModel: networks }
    // kali-looks: one row per network, as on a Mac: of several saved profiles for one
    // network (UA-Secure, UA-Secure 1), the one in use, or else the one used last
    Instantiator {
        id: savedWifi
        model: view.connections
        delegate: QtObject {
            required property var model
            readonly property string ssid: model.Type === Network.Enums.Wireless && model.ConnectionPath
                ? (model.Ssid || model.Name || "") : ""
            readonly property string path: model.ConnectionPath || ""
            readonly property bool inUse: model.ConnectionState === Network.Enums.Activated
                || model.ConnectionState === Network.Enums.Activating
            readonly property real used: model.TimeStamp ? Number(new Date(model.TimeStamp)) || 0 : 0
        }
    }
    function keptPath(ssid) {
        let best = null;
        for (let i = 0; i < savedWifi.count; ++i) {
            const c = savedWifi.objectAt(i);
            if (!c || c.ssid !== ssid) continue;
            if (c.inUse) return c.path;
            if (!best || c.used > best.used) best = c;
        }
        return best ? best.path : "";
    }
'''

EDITS = [
    ("WifiView.qml", "    Network.AppletProxyModel { id: available; sourceModel: networks }\n", KEPT),
    ("WifiView.qml",
     '''                    visible: model.Type === Network.Enums.Wireless && !!model.ConnectionPath
                    text: model.Name || ""''',
     '''                    visible: model.Type === Network.Enums.Wireless && !!model.ConnectionPath
                        && view.keptPath(model.Ssid || model.Name || "") === model.ConnectionPath // kali-looks
                    text: model.Ssid || model.Name || "" // kali-looks: the network's name'''),
    ("WifiView.qml",
     '''                    visible: view.otherNetworksExpanded && model.Type === Network.Enums.Wireless && !model.ConnectionPath
                    text: model.Name || ""''',
     '''                    visible: view.otherNetworksExpanded && model.Type === Network.Enums.Wireless && !model.ConnectionPath
                    text: model.Ssid || model.Name || "" // kali-looks: the network's name'''),
    ("ControlView.qml",
     '            readonly property string name: model.Name || ""\n',
     '            readonly property string name: (wifi && model.Ssid) || model.Name || "" // kali-looks: the network\'s name\n'),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    texts = {}
    for rel, old, new in EDITS:
        texts.setdefault(rel, (ui / rel).read_text())
    patched = already = 0
    for rel, old, new in EDITS:
        s = texts[rel]
        if new in s:
            already += 1
        elif old in s:
            texts[rel] = s.replace(old, new, 1)
            patched += 1
        else:
            sys.exit(f"control center wifi names: {rel} changed upstream; not patched")
    for rel, s in texts.items():
        if (ui / rel).read_text() != s:
            (ui / rel).write_text(s)
    print(f"control center wifi names: {patched} edits made, {already} already in place")


if __name__ == "__main__":
    main()

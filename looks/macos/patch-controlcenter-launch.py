#!/usr/bin/env python3
"""kali-looks: Control Center links open their window again ("Bluetooth Settings…" did nothing).

The "… Settings" links under Bluetooth, Wi-Fi, Sound, Battery, Notifications and Displays,
and the Screen Sharing and Screenshot buttons, started their program as a child of the
popup ("systemsettings kcm_bluetooth"). When the popup closes, Plasma ends its children
("QProcess: Destroyed while process is still running"), so System Settings died before its
window showed. Started detached (setsid -f), like the rest of the Control Center's links.
Patches the Control Center's source before it's built, or an installed copy; safe to run again.

  patch-controlcenter-launch.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"

# (file in contents/ui, upstream text, patched text)
EDITS = [
    ('SettingsLink.qml',
     'runner.connectSource("systemsettings " + module);',
     'runner.connectSource("setsid -f systemsettings " + module + " >/dev/null 2>&1");'),
    ('ControlCommands.qml',
     'display: "systemsettings kcm_kscreen",',
     'display: "setsid -f systemsettings kcm_kscreen >/dev/null 2>&1",'),
    ('ControlCommands.qml',
     'sharing: "kdeconnect-app",',
     'sharing: "setsid -f kdeconnect-app >/dev/null 2>&1",'),
    ('ControlCommands.qml',
     'screenshot: "spectacle -r -d 300"',
     'screenshot: "setsid -f spectacle -r -d 300 >/dev/null 2>&1"'),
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
            sys.exit(f"control center launch: {rel} changed upstream; not patched")
    for rel, s in texts.items():
        f = ui / rel
        if f.read_text() != s:
            f.write_text(s)
    print(f"control center launch: {patched} edits made, {already} already in place")


if __name__ == "__main__":
    main()

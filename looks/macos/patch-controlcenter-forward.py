#!/usr/bin/env python3
"""kali-looks: Control Center settings links bring System Settings forward.

Every "... Settings" link and right-click in the Control Center starts
"systemsettings <page>". When System Settings was already open but minimized or
behind other windows, it only switched page there and nothing seemed to happen.
They now go through kali-looks-settings (looks/macos/settings-open), which opens
the page and brings the window forward. Run after patch-controlcenter-launch.py and
patch-controlcenter-settings.py. Patches the Control Center's source before it's
built, or an installed copy; safe to run again.

  patch-controlcenter-forward.py <macos-tahoe source tree | installed plasmoid folder>
"""
import sys
from pathlib import Path

SRC_UI = "src/offline/plasmoids/org.kde.mac-tahoe-liquid-kde.controlcenter/contents/ui"
HELPER = "$HOME/.local/bin/kali-looks-settings "

# (file, old, new): every way the Control Center starts System Settings
EDITS = [
    ("ControlAction.qml",
     'connectSource("setsid -f " + (action.settingsPage.indexOf("kcm_") === 0 ? "systemsettings " : "")\n'
     '                          + action.settingsPage + " >/dev/null 2>&1");',
     'connectSource("' + HELPER + '" + action.settingsPage + " >/dev/null 2>&1");'),
    ("ControlView.qml", "setsid -f systemsettings ", HELPER),
    ("DisplayDetails.qml", "setsid -f systemsettings ", HELPER),
    ("SettingsLink.qml", "setsid -f systemsettings ", HELPER),
    ("ControlCommands.qml", "setsid -f systemsettings ", HELPER),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = Path(sys.argv[1]).expanduser()
    ui = base / "contents/ui" if (base / "contents/ui").is_dir() else base / SRC_UI
    changed = 0
    for rel, old, new in EDITS:
        f = ui / rel
        if not f.exists():
            continue
        s = f.read_text()
        if old in s:
            f.write_text(s.replace(old, new))
            changed += 1
    print(f"control center forward: {changed} files changed")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""kali-looks: maximized windows ignore closed Dock windows.

KWin keeps closed windows in its stacking order for a while (for close animations).
When Plasma moves or rebuilds the Dock, the old Dock window lingers there as a closed
window, sometimes on the other screen at the first screen's height. The Tahoe Shell's
"Dock follows screen" script took that ghost for the Dock and cut windows maximized on
the other screen short (a 1440 px screen stopped ~300 px early). This skips closed
windows when looking for the Dock. Patches the source tree and, when given, the
installed copy; safe to run again.

  patch-dock-ghost.py <macos-tahoe source tree> [kwin data dir, e.g. ~/.local/share/kwin]
"""
import sys
from pathlib import Path

MARK = "kali-looks: skip closed Dock windows"
REL_SRC = "kwin-scripts/mttkde-dock-follows-screen/contents/code/main.js"
REL_INST = "scripts/mttkde-dock-follows-screen/contents/code/main.js"
OLD = "        if (w.dock && !w.hidden && w.output === output"
NEW = "        // " + MARK + "\n        if (w.dock && !w.deleted && !w.hidden && w.output === output"


def patch(path):
    if not path.exists():
        return f"{path}: not found"
    s = path.read_text()
    if MARK in s:
        return f"{path}: already patched"
    if OLD not in s:
        sys.exit(f"dock ghost: {path} changed upstream; not patched")
    path.write_text(s.replace(OLD, NEW, 1))
    return f"{path}: patched"


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    print("dock ghost:", patch(Path(sys.argv[1]) / "src/offline" / REL_SRC))
    if len(sys.argv) == 3:
        print("dock ghost:", patch(Path(sys.argv[2]).expanduser() / REL_INST))


if __name__ == "__main__":
    main()

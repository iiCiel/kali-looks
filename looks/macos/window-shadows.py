#!/usr/bin/env python3
"""kali-looks: window shadows as on a Mac, for the macOS Tahoe look and its skins.

The Tahoe Shell's window frames carry a shadow but ship with it switched off
(opacity:0 on the shadow pieces). A Mac's front window has a wide soft shadow and the
windows behind it a lighter one. Safe to run again: the originals are kept in
decoration.svg.kali-looks-orig and every run starts from them.

  window-shadows.py [--off]
"""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ACTIVE, INACTIVE = 0.50, 0.26
MARK = "<!-- kali-looks: window shadows on -->"
HREF = "{http://www.w3.org/1999/xlink}href"


def aliases(nodes, root):
    """root and every gradient that points at it, directly or not"""
    ids = {root}
    while True:
        more = {n.get("id") for n in nodes if n.get(HREF, "").removeprefix("#") in ids}
        if more <= ids:
            return ids
        ids |= more


def restyle(svg):
    nodes = list(ET.fromstring(svg).iter())
    for root, strength in (("shadow_active", ACTIVE), ("shadow_inactive", INACTIVE)):
        svg = re.sub(
            rf'<linearGradient\b[^>]*\bid="{root}"[^>]*>.*?</linearGradient>',
            lambda m: re.sub(r"(stop-opacity:)([\d.]+)",
                             lambda s: f"{s[1]}{float(s[2]) * strength:.6g}", m[0]),
            svg, flags=re.S)
        ids = aliases(nodes, root)

        def show(m):
            fill = re.search(r"fill:url\(#([^)]*)\)", m[0])
            if not fill or fill[1] not in ids:
                return m[0]
            return re.sub(r"(?<![-\w])opacity:[\d.]+", "opacity:1", m[0])
        svg = re.sub(r"<path\b[^>]*>", show, svg)
    return svg


def main():
    changed = 0
    for svg in sorted(Path.home().glob(".local/share/aurorae/themes/*LiquidKde-*/decoration.svg")):
        orig = svg.with_name("decoration.svg.kali-looks-orig")
        now = svg.read_text(encoding="utf-8")
        if "--off" in sys.argv:
            new = orig.read_text(encoding="utf-8") if orig.exists() else now
        else:
            # a fresh install writes the frame again with its shadow off: that's the new original
            if not orig.exists() or MARK not in now:
                orig.write_text(now, encoding="utf-8")
            new = restyle(orig.read_text(encoding="utf-8")).rstrip() + "\n" + MARK + "\n"
        if new != now:
            svg.write_text(new, encoding="utf-8")
            changed += 1
    print(f"window shadows: {changed} frames changed")


if __name__ == "__main__":
    main()

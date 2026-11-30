#!/usr/bin/env python3
"""kali-looks: keep the glass effect from stalling the screen.

On X11 the Control Center (and other glass popups) re-send their blur region every frame
they animate: the volume slider's knob fading in, the panel opening. Each time, the
Acrylic Glass KWin effect worked out the shape of every tile again, about 30 ms for the
Control Center's 625 rectangles, on KWin's main thread. A click on the volume slider
queued dozens of those and froze the whole screen for half a second to a second and a half.

* An unchanged region keeps the tile shapes it already has.
* Tiles are grouped with a union-find instead of rebuilding a region per rectangle
  (under 1 ms instead of ~17 ms), so a region that really changed is quick too.

Patches the macOS Tahoe source before it's built; safe to run again.

  patch-glass-speed.py <macos-tahoe source tree>
"""
import sys
from pathlib import Path

SRC = "src/offline/kwin-effects/acrylic-glass/src"

GROUPING_OLD = """    QList<QRegion> islands;
    for (const QRect &rect : region) {
        QRegion island(rect);
        for (qsizetype i = 0; i < islands.size();) {
            QRegion neighbors;
            for (const QRect &part : island) neighbors += part.adjusted(-1, -1, 1, 1);
            if (!(neighbors & islands[i]).isEmpty()) {
                island += islands.takeAt(i);
                i = 0;
            } else ++i;
        }
        islands.append(island);
    }
"""

GROUPING_NEW = """    // kali-looks: glass speed. Same islands (rectangles touching within a pixel),
    // grouped with a union-find instead of a region rebuilt for every rectangle.
    const QList<QRect> rects(region.begin(), region.end());
    QList<qsizetype> parent(rects.size());
    for (qsizetype i = 0; i < rects.size(); ++i) parent[i] = i;
    const auto root = [&parent](qsizetype i) {
        while (parent[i] != i) i = parent[i] = parent[parent[i]];
        return i;
    };
    for (qsizetype i = 0; i < rects.size(); ++i) {
        const QRect grown = rects[i].adjusted(-1, -1, 1, 1);
        for (qsizetype j = i + 1; j < rects.size(); ++j) {
            if (grown.intersects(rects[j])) parent[root(j)] = root(i);
        }
    }
    QList<qsizetype> roots;
    QList<QRegion> islands;
    for (qsizetype i = 0; i < rects.size(); ++i) {
        const qsizetype r = root(i);
        qsizetype at = roots.indexOf(r);
        if (at < 0) { at = roots.size(); roots.append(r); islands.append(QRegion()); }
        islands[at] += rects[i];
    }
"""

UPDATE_OLD = """        BlurEffectData& data = m_windows[w];
        data.content = content;
        data.frame = frame;
        data.clientShapes.clear();
        if (!w->decoration() && content.has_value() && !frame.has_value()"""

UPDATE_NEW = """        BlurEffectData& data = m_windows[w];
        // kali-looks: glass speed. Popups re-send an unchanged region every frame they
        // animate; working the tile shapes out again each time stalled the compositor.
        const QRect shapeBounds = w->contentsRect().toRect();
        const bool shapesCurrent = data.shapesComputed && data.content == content
            && data.frame == frame && data.shapeBounds == shapeBounds;
        data.content = content;
        data.frame = frame;
        if (!shapesCurrent) {
            data.shapeBounds = shapeBounds;
            data.shapesComputed = true;
            data.clientShapes.clear();
        }
        if (!shapesCurrent && !w->decoration() && content.has_value() && !frame.has_value()"""

HEADER_OLD = """    QList<ClientBlurShape> clientShapes;
"""
HEADER_NEW = """    QList<ClientBlurShape> clientShapes;
    // kali-looks: glass speed (the bounds the shapes above were worked out for)
    QRect shapeBounds;
    bool shapesComputed = false;
"""

EDITS = [
    ("kali-looks: glass speed. Same islands", "roundedblurshape.h", GROUPING_OLD, GROUPING_NEW),
    ("kali-looks: glass speed. Popups", "effect.cpp", UPDATE_OLD, UPDATE_NEW),
    ("kali-looks: glass speed (the bounds", "effect.h", HEADER_OLD, HEADER_NEW),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser() / SRC
    texts = {}
    for mark, rel, old, _ in EDITS:
        s = texts.setdefault(rel, (src / rel).read_text())
        if mark not in s and s.count(old) != 1:
            sys.exit(f"glass speed: {rel} changed upstream; not patched")
    results = []
    for mark, rel, old, new in EDITS:
        if mark in texts[rel]:
            results.append("already")
        else:
            texts[rel] = texts[rel].replace(old, new, 1)
            results.append("patched")
    for rel, s in texts.items():
        (src / rel).write_text(s)
    print("glass speed: tile grouping %s, unchanged regions %s/%s" % tuple(results))


if __name__ == "__main__":
    main()

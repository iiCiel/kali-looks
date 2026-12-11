#!/usr/bin/env python3
"""kali-looks: Desktop Look, a small window to pick how the macOS Tahoe look is dressed:
plain macOS Tahoe or one of the skins (Storybook, Adventure Tale, Seasons, Pixel Quest). Opens from Control Center → Look, from
Launchpad ("Desktop Look"), or as `kali-looks-look-picker`.

Picking one runs `storybook/storybook.py use <name>` (the same as `looks skin <name>`)
and shows its progress; the switch takes about ten seconds.
"""
import os
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QProcess, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPixmap
from PyQt6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar,
                             QPushButton, QVBoxLayout, QWidget)

HERE = Path(__file__).resolve().parent
ENGINE = HERE / "storybook/storybook.py"
sys.path.insert(0, str(HERE / "storybook"))
import storybook as engine  # noqa: E402

HOME = Path.home()
TAHOE_PICS = [
    HOME / ".local/share/kali-looks/src/macos-tahoe/src/offline/wallpapers/MacTahoe/contents/images/3840x2160.jpg",
    HOME / ".local/share/wallpapers/MacTahoe-Beach-Day/contents/images/3840x2160.jpg",
]
CARD_W, PIC_H = 250, 141


def looks():
    out = [("tahoe", "macOS Tahoe", "The Mac look as Apple draws it: glass, SF Pro and blue",
            next((p for p in TAHOE_PICS if p.is_file()), None))]
    for name in engine.SKINS:
        s = engine.load_skin(name)
        out.append((name, s.TITLE, s.BLURB, s.DIR / "art" / s.PREVIEW))
    return out


def rounded(pic, w, h, r=12):
    src = QPixmap(str(pic)) if pic else QPixmap()
    out = QPixmap(w, h)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    path = QPainterPath()
    path.addRoundedRect(0, 0, w, h, r, r)
    p.setClipPath(path)
    if src.isNull():
        p.fillRect(0, 0, w, h, QColor("#8aa4c8"))
    else:
        s = src.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                       Qt.TransformationMode.SmoothTransformation)
        p.drawPixmap((w - s.width()) // 2, (h - s.height()) // 2, s)
    p.end()
    return out


class Card(QFrame):
    def __init__(self, picker, name, title, blurb, pic, current):
        super().__init__()
        self.picker, self.name = picker, name
        self.setObjectName("card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedWidth(CARD_W + 24)
        self.setAccessibleName(f"{title}{' (current)' if current else ''}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 14)
        lay.setSpacing(8)
        img = QLabel()
        img.setPixmap(rounded(pic, CARD_W, PIC_H))
        img.setFixedSize(CARD_W, PIC_H)
        lay.addWidget(img)
        head = QHBoxLayout()
        t = QLabel(title)
        f = t.font()
        f.setPointSizeF(f.pointSizeF() * 1.25)
        f.setWeight(QFont.Weight.DemiBold)
        t.setFont(f)
        head.addWidget(t)
        head.addStretch()
        if current:
            tick = QLabel("✓ Current")
            tick.setObjectName("current")
            head.addWidget(tick)
        lay.addLayout(head)
        b = QLabel(blurb)
        b.setWordWrap(True)
        b.setObjectName("blurb")
        # wrapped text only learns its height once laid out: room for three lines up front
        b.setMinimumHeight(b.fontMetrics().lineSpacing() * 3 + 4)
        b.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        lay.addWidget(b)
        lay.addStretch()
        self.set_selected(current)

    def set_selected(self, on):
        self.setProperty("selected", on)
        self.style().unpolish(self)
        self.style().polish(self)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.picker.pick(self)


class Picker(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Desktop Look")
        self.current = engine.chosen()
        self.proc = None
        outer = QVBoxLayout(self)
        outer.setSizeConstraint(QVBoxLayout.SizeConstraint.SetMinimumSize)
        outer.setContentsMargins(22, 20, 22, 20)
        outer.setSpacing(14)
        h = QLabel("Choose how your Mac desktop looks")
        f = h.font()
        f.setPointSizeF(f.pointSizeF() * 1.45)
        f.setWeight(QFont.Weight.DemiBold)
        h.setFont(f)
        outer.addWidget(h)
        sub = QLabel("Wallpaper, colors, icons, window buttons, fonts and a friend on the desktop change "
                     "together. Your files and apps stay as they are.")
        sub.setWordWrap(True)
        sub.setObjectName("blurb")
        sub.setMinimumHeight(sub.fontMetrics().lineSpacing() * 2 + 4)
        outer.addWidget(sub)
        row = QGridLayout()                  # three looks to a row
        row.setSpacing(14)
        self.cards = []
        for i, (name, title, blurb, pic) in enumerate(looks()):
            c = Card(self, name, title, blurb, pic, name == self.current)
            self.cards.append(c)
            row.addWidget(c, i // 3, i % 3)
        outer.addLayout(row)
        self.status = QLabel("")
        self.status.setObjectName("blurb")
        self.bar = QProgressBar()
        self.bar.setRange(0, 0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.bar.hide()
        foot = QHBoxLayout()
        foot.addWidget(self.status, 1)
        self.close_btn = QPushButton("Done")
        self.close_btn.setMinimumHeight(32)
        self.close_btn.clicked.connect(self.close)
        foot.addWidget(self.close_btn)
        outer.addWidget(self.bar)
        outer.addLayout(foot)
        self.setStyleSheet("""
            QFrame#card { border-radius: 16px; border: 2px solid transparent;
                          background: palette(base); }
            QPushButton { border-radius: 10px; padding: 4px 18px; background: palette(button);
                          border: 1px solid palette(mid); }
            QPushButton:hover { border-color: palette(highlight); }
            QProgressBar { border: none; border-radius: 3px; background: palette(mid); }
            QProgressBar::chunk { border-radius: 3px; background: palette(highlight); }
            QFrame#card:hover { border-color: palette(mid); }
            QFrame#card[selected="true"] { border-color: palette(highlight); }
            QLabel#current { color: palette(highlight); font-weight: 600; }
            QLabel#blurb { color: palette(placeholder-text); }
        """)

    def pick(self, card):
        if self.proc or card.name == self.current:
            return
        for c in self.cards:
            c.set_selected(c is card)
            c.setEnabled(False)
        title = next(t for n, t, _, _ in looks() if n == card.name)
        self.status.setText(f"Switching to {title}… about ten seconds. The screen may flicker.")
        self.bar.show()
        self.close_btn.setEnabled(False)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.proc.finished.connect(lambda code, _s: self.done(card, title, code))
        self.proc.start(sys.executable, [str(ENGINE), "use", card.name])

    def done(self, card, title, code):
        self.bar.hide()
        self.close_btn.setEnabled(True)
        out = bytes(self.proc.readAll()).decode(errors="replace").strip()
        self.proc = None
        for c in self.cards:
            c.setEnabled(True)
        if code == 0:
            self.current = card.name
            self.status.setText(f"{title} is on. Window titles change fully at your next login.")
            subprocess.Popen(["notify-send", "-a", "Desktop Look", "-i", "preferences-desktop-theme",
                              f"{title} is on", "Window titles change fully at your next login."])
            QTimer.singleShot(2500, self.close)
        else:
            self.status.setText("That didn't work: " + (out.splitlines()[-1] if out else f"exit {code}"))


def kde_colors(app):
    """This look's colors and font from kdeglobals, so the window matches the look whatever
    Qt PyQt6 brought along (a pip PyQt6 can't load KDE's own style plugins)."""
    import configparser
    cfg = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config") / "kdeglobals"
    c = configparser.ConfigParser(interpolation=None, strict=False)
    c.optionxform = str
    try:
        c.read(cfg)
    except configparser.Error:
        return

    def col(group, key):
        try:
            return QColor(*(int(v) for v in c[group][key].split(",")[:3]))
        except (KeyError, ValueError):
            return None

    from PyQt6.QtGui import QPalette
    R = QPalette.ColorRole
    pal = app.palette()
    for role, group, key in (
            (R.Window, "Colors:Window", "BackgroundNormal"), (R.WindowText, "Colors:Window", "ForegroundNormal"),
            (R.Base, "Colors:View", "BackgroundNormal"), (R.AlternateBase, "Colors:View", "BackgroundAlternate"),
            (R.Text, "Colors:View", "ForegroundNormal"), (R.PlaceholderText, "Colors:View", "ForegroundInactive"),
            (R.Button, "Colors:Button", "BackgroundNormal"), (R.ButtonText, "Colors:Button", "ForegroundNormal"),
            (R.Highlight, "Colors:Selection", "BackgroundNormal"),
            (R.HighlightedText, "Colors:Selection", "ForegroundNormal"),
            (R.Mid, "Colors:Window", "BackgroundAlternate"), (R.Link, "Colors:View", "ForegroundLink")):
        v = col(group, key)
        if v:
            pal.setColor(role, v)
    app.setStyle("Fusion")
    app.setPalette(pal)
    try:
        family, size = c["General"]["font"].split(",")[:2]
        app.setFont(QFont(family, int(float(size))))
    except (KeyError, ValueError):
        pass


def main():
    if os.environ.get("XDG_CONFIG_HOME", "").rstrip("/").split("/")[-1] != "macos" and "--any" not in sys.argv:
        subprocess.run(["notify-send", "-a", "Desktop Look", "Desktop Look",
                        "Log into macOS Tahoe first: the looks dress that desktop."])
        return
    app = QApplication(sys.argv)
    app.setApplicationName("Desktop Look")
    app.setDesktopFileName("kali-looks-look-picker")
    kde_colors(app)
    w = Picker()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

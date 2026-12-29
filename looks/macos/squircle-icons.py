#!/usr/bin/env python3
"""kali-looks: every app icon in the same rounded square, as macOS Tahoe does.

Tahoe draws an icon that isn't a rounded square (round, free-form, or a plain square)
smaller, on a gray rounded-square plate, and clips square ones to the shape. The icon
theme covers the apps it knows; this does the rest, from each app's own icon, into the
MacTahoeLiquidKde icon themes only, so the other looks keep the app's icon as it is.

An app whose .desktop file names a picture by path can't be themed: its Icon= becomes a
name (kali-looks-<app>), with the original picture installed under that name in hicolor
for the other looks (X-Kali-Looks-Icon= keeps the path).

  squircle-icons.py          new or changed icons only
  squircle-icons.py --all    draw them again
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ.pop("QT_QPA_PLATFORMTHEME", None)
from PyQt6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt  # noqa: E402
from PyQt6.QtGui import QColor, QGuiApplication, QIcon, QImage, QLinearGradient, QPainter  # noqa: E402

HOME = Path.home()
ICONS = HOME / ".local/share/icons"
THEMES = ("MacTahoeLiquidKde-Icons", "MacTahoeLiquidKde-Icons-dark")
STAMPS = HOME / ".local/share/kali-looks/squircle-icons"
SIZE = 256
APP_DIRS = [HOME / ".local/share/applications", HOME / "Desktop",
            HOME / ".local/share/flatpak/exports/share/applications",
            Path("/var/lib/flatpak/exports/share/applications"),
            Path("/usr/local/share/applications"), Path("/usr/share/applications")]


def image(icon, size=SIZE):
    pix = icon.pixmap(size, size)
    img = pix.toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
    if img.isNull():
        return img
    if img.width() != size or img.height() != size:
        img = img.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        full = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
        full.fill(0)
        p = QPainter(full)
        p.drawImage((size - img.width()) // 2, (size - img.height()) // 2, img)
        p.end()
        img = full
    return img


def shape(img):
    """(box of what's drawn, share of that box that's solid)"""
    small = img.scaled(128, 128, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
    alpha = [[small.pixelColor(x, y).alpha() for x in range(128)] for y in range(128)]
    xs = [x for x in range(128) if any(alpha[y][x] > 40 for y in range(128))]
    ys = [y for y in range(128) if any(a > 40 for a in alpha[y])]
    if not xs:
        return None, 0
    x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
    solid = sum(alpha[y][x] > 200 for y in range(y0, y1) for x in range(x0, x1))
    return QRectF(x0 / 128, y0 / 128, (x1 - x0) / 128, (y1 - y0) / 128), solid / ((x1 - x0) * (y1 - y0))


MARK = "kali-looks: rounded square"


def save(img, path):
    """a PNG inside an SVG: KDE only looks for .svg in a theme's scalable folder"""
    data = QByteArray()
    buf = QBuffer(data)
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    img.save(buf, "PNG")
    png = bytes(data.toBase64()).decode()
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                    f'width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}"><!-- {MARK} -->'
                    f'<image width="{SIZE}" height="{SIZE}" xlink:href="data:image/png;base64,{png}"/></svg>\n')


def canvas():
    img = QImage(SIZE, SIZE, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    return img


def scaled(box):
    return QRectF(box.x() * SIZE, box.y() * SIZE, box.width() * SIZE, box.height() * SIZE)


def redraw(img, box, solid, mask, plate, dark):
    """the Tahoe version of an icon, or None when it already has the shape"""
    square = abs(box.width() - box.height()) < 0.04
    if square and 0.9 <= solid <= 0.97 and box.width() <= 0.92:
        return None
    out = canvas()
    p = QPainter(out)
    p.setRenderHints(QPainter.RenderHint.SmoothPixmapTransform | QPainter.RenderHint.Antialiasing)
    if square and solid > 0.93:            # a square, or the shape drawn too big: fill the plate
        p.drawImage(plate, img, scaled(box))
    else:
        fill = QLinearGradient(0, plate.top(), 0, plate.bottom())
        fill.setColorAt(0, QColor("#6c6c70" if dark else "#b4b4b9"))
        fill.setColorAt(1, QColor("#4a4a4e" if dark else "#929297"))
        p.fillRect(plate, fill)
        inner = plate.width() * 0.76
        ratio = box.width() / box.height()
        w, h = (inner, inner / ratio) if ratio >= 1 else (inner * ratio, inner)
        c = plate.center()
        p.drawImage(QRectF(c.x() - w / 2, c.y() - h / 2, w, h), img, scaled(box))
    p.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    p.drawImage(0, 0, mask)
    p.end()
    return out


def name_for_path(entry, text, path):
    """gives an app with Icon=/some/file.png a themeable icon name"""
    name = "kali-looks-" + re.sub(r"[^A-Za-z0-9.-]+", "-", entry.stem).strip("-").lower()
    src = Path(path)
    if not src.is_file() or not os.access(entry, os.W_OK) or entry.is_symlink():
        return None
    if src.suffix.lower() == ".svg":
        dst = ICONS / "hicolor/scalable/apps" / f"{name}.svg"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    else:
        dst = ICONS / "hicolor/512x512/apps" / f"{name}.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not image(QIcon(str(src))).save(str(dst)):
            return None
    new = re.sub(r"(?m)^Icon=.*$", lambda _: f"Icon={name}\nX-Kali-Looks-Icon={path}", text, count=1)
    entry.write_text(new, encoding="utf-8")
    print(f"app icons: {entry.name}: {path} is now the icon {name}")
    return name


def main():
    app = QGuiApplication(sys.argv[:1])  # noqa: F841
    again = "--all" in sys.argv
    QIcon.setThemeSearchPaths([str(ICONS), "/usr/share/icons", "/var/lib/flatpak/exports/share/icons",
                               str(HOME / ".local/share/flatpak/exports/share/icons")])
    QIcon.setFallbackSearchPaths(["/usr/share/pixmaps", str(HOME / ".local/share/pixmaps")])
    names = {}
    for folder in APP_DIRS:
        for entry in sorted(folder.glob("*.desktop")) if folder.is_dir() else []:
            try:
                text = entry.read_text(encoding="utf-8", errors="surrogateescape")
            except OSError:
                continue
            icon = re.search(r"(?m)^Icon=(.+)$", text)
            if not icon or re.search(r"(?m)^(NoDisplay|Hidden)=true", text):
                continue
            icon = icon[1].strip()
            if icon.startswith("/"):
                try:
                    icon = name_for_path(entry, text, icon)
                except (OSError, UnicodeError):
                    icon = None
            if icon and "/" not in icon:
                names.setdefault(icon, entry.name)
    STAMPS.mkdir(parents=True, exist_ok=True)
    changed = 0
    for theme in THEMES:
        apps = ICONS / theme / "apps/scalable"
        if not apps.is_dir() or (theme != THEMES[0] and apps.resolve() == (ICONS / THEMES[0] / "apps/scalable").resolve()):
            continue                        # the dark theme shares the light one's app icons
        QIcon.setThemeName(theme)
        mask = image(QIcon(str(apps / "gwenview.svg")) if (apps / "gwenview.svg").exists() else QIcon.fromTheme("gwenview"))
        box, solid = shape(mask)
        if box is None or not 0.9 <= solid <= 0.97:
            print(f"app icons: {theme} has no rounded-square icon to take the shape from")
            continue
        plate = scaled(box)
        for name in sorted(names):
            stamp = STAMPS / f"{theme}--{name}"
            ours = apps / f"{name}.svg"
            if stamp.exists() and not again:
                continue
            if ours.is_file() and MARK in ours.read_text(errors="replace")[:200]:
                ours.unlink()
            # the theme's own icons are left alone, whatever their shape
            if any((ICONS / theme / d / f"{name}.svg").exists() for d in ("apps/scalable", "apps/32", "apps/22", "apps/16")):
                continue
            icon = QIcon.fromTheme(name)
            if icon.isNull():
                continue
            img = image(icon)
            box, solid = shape(img) if not img.isNull() else (None, 0)
            if box is None:
                continue
            new = redraw(img, box, solid, mask, plate, theme.endswith("-dark"))
            if new is not None:
                save(new, ours)
                changed += 1
            stamp.write_text("drawn\n" if new is not None else "fine\n")
    if changed:
        for theme in THEMES:
            cache = ICONS / theme / "icon-theme.cache"
            if cache.exists() and shutil.which("gtk-update-icon-cache"):
                subprocess.run(["gtk-update-icon-cache", "-f", "-q", str(ICONS / theme)], check=False)
        (HOME / ".cache/icon-cache.kcache").unlink(missing_ok=True)
        subprocess.run(["kbuildsycoca6"], check=False, capture_output=True)
        print(f"app icons: {changed} drawn in Tahoe's rounded square")


if __name__ == "__main__":
    main()

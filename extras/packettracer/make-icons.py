#!/usr/bin/env python3
"""File icons for Packet Tracer's files: Packet Tracer's own file icon (the one Windows shows),
at every size. Packet Tracer only ships it at 48 pixels; larger sizes are smoothly enlarged
from it. (An earlier version drew it small on the icon theme's blank page, Mac-style; that
looked like a broken preview.)

The icons go into every icon theme the looks use (~/.local/share/icons/<theme>/...), not
just hicolor: KDE's icon search tries shorter names inside the theme ("application") before
it looks in hicolor, so with the icons only in hicolor MacTahoe's blank "application" page
won. hicolor gets them too (Xfce, GTK apps).

The artwork comes from your installed Packet Tracer (its AppImage, or the icons its
installer put in hicolor), so none of Cisco's artwork is kept in this repo.

  make-icons.py [Packet Tracer AppImage]
"""
import base64
import configparser
import glob
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
SHARE = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
ICON_BASES = [SHARE / "icons", HOME / ".icons", Path("/usr/local/share/icons"), Path("/usr/share/icons")]
LOOKS_CFG = SHARE / "kali-looks/config"
# file type -> Packet Tracer's own art for it
TYPES = {"pkt": "pkt.png", "pka": "pka.png", "pkz": "pkz.png", "pks": "pkt.png", "pksz": "pksz.png"}
SKIP_THEMES = {"hicolor", "breeze", "breeze-dark", "oxygen", "oxygen-icons5", "Adwaita", "gnome"}


# ---- Packet Tracer's art ----------------------------------------------------------------

def art_from_appimage(appimage, tmp):
    """Packet Tracer's opt/pt/art/*.png out of its AppImage."""
    if not appimage or not os.access(appimage, os.X_OK):
        return {}
    off = subprocess.run([appimage, "--appimage-offset"], capture_output=True, text=True).stdout.strip()
    names = [f"opt/pt/art/{n}" for n in set(TYPES.values())]
    if off.isdigit() and shutil.which("unsquashfs"):
        subprocess.run(["unsquashfs", "-o", off, "-d", f"{tmp}/x", "-f", appimage, *names], capture_output=True)
    else:
        for n in names:
            subprocess.run([appimage, "--appimage-extract", n], cwd=tmp, capture_output=True)
    found = {}
    for n in set(TYPES.values()):
        for p in (Path(tmp) / "x/opt/pt/art" / n, Path(tmp) / "squashfs-root/opt/pt/art" / n):
            if p.is_file():
                found[n] = p
    return found


def art_for(typ, art):
    src = art.get(TYPES[typ])
    if src:
        return src
    for cand in (f"/usr/share/icons/hicolor/48x48/mimetypes/application-x-{typ}.png",
                 "/usr/share/icons/hicolor/48x48/mimetypes/application-x-pkt.png"):
        if os.path.isfile(cand):
            return Path(cand)
    return None


# ---- icon themes --------------------------------------------------------------------------

def theme_index(name):
    for b in ICON_BASES:
        if (b / name / "index.theme").is_file():
            c = configparser.ConfigParser(strict=False, interpolation=None)
            c.optionxform = str
            c.read(b / name / "index.theme")
            return c
    return None


def kde_icon_theme(cfg):
    for f in (cfg / "kdeglobals", cfg / "kdedefaults/kdeglobals"):
        try:
            group = None
            for line in f.read_text(errors="replace").splitlines():
                if line.startswith("["):
                    group = line.strip()
                elif group == "[Icons]" and line.startswith("Theme="):
                    return line.split("=", 1)[1].strip()
        except OSError:
            pass
    return None


def themes_in_use():
    """The icon themes of every look (and their dark twins and what they inherit)."""
    cfgs = [d for d in LOOKS_CFG.iterdir() if d.is_dir()] if LOOKS_CFG.is_dir() else []
    cfgs.append(Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config"))
    todo = [t for t in (kde_icon_theme(c) for c in cfgs) if t]
    todo += [t + "-dark" for t in todo]
    seen = []
    while todo:
        t = todo.pop(0)
        if t in seen or t in SKIP_THEMES:
            continue
        idx = theme_index(t)
        if idx is None:
            continue
        seen.append(t)
        todo += [x.strip() for x in idx["Icon Theme"].get("Inherits", "").split(",") if x.strip()]
    return seen


def mime_dirs(idx):
    """[(subdir, size in px, scalable-with-svgs?)] of a theme's MimeTypes folders."""
    out = []
    for s in idx.sections():
        sec = idx[s]
        if sec.get("Context") != "MimeTypes" or "symbolic" in s:
            continue
        size = int(sec.get("Size", "48")) * int(sec.get("Scale", "1"))
        out.append((s, size, sec.get("Type") == "Scalable"))
    return out


# ---- drawing ------------------------------------------------------------------------------


def art_png(art, size):
    """Packet Tracer's art at this size: as shipped at 48, smoothly scaled otherwise."""
    from PIL import Image, ImageFilter
    if art.size == (size, size):
        return art.copy()
    im = art.resize((size, size), Image.LANCZOS)
    if size > art.size[0] * 1.5:  # enlarged a lot: sharpen the soft edges a little
        im = im.filter(ImageFilter.UnsharpMask(radius=max(1, size / 96), percent=60, threshold=2))
    return im


def art_svg(art):
    """An SVG holding the art enlarged to 256 (for themes' scalable folders)."""
    buf = io.BytesIO()
    art_png(art, 256).save(buf, "PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="256" height="256" viewBox="0 0 256 256">'
            f'<image width="256" height="256" xlink:href="data:image/png;base64,{data}"/></svg>\n')


# ---- main ---------------------------------------------------------------------------------

def main():
    from PIL import Image
    appimage = sys.argv[1] if len(sys.argv) > 1 else next(iter(glob.glob("/opt/pt/packettracer*.AppImage")), "")
    written = {}
    with tempfile.TemporaryDirectory() as tmp:
        art = art_from_appimage(appimage, tmp)
        logos = {t: art_for(t, art) for t in TYPES}
        logos = {t: p for t, p in logos.items() if p}
        if not logos:
            print("Packet Tracer file icons: none (Packet Tracer not found)")
            return 1
        imgs = {t: Image.open(p).convert("RGBA") for t, p in logos.items()}

        # every theme the looks use, in its own folders
        for theme in themes_in_use():
            dirs = mime_dirs(theme_index(theme))
            for sub, size, scalable in dirs:
                out = SHARE / "icons" / theme / sub
                out.mkdir(parents=True, exist_ok=True)
                for typ in logos:
                    for old in (out / f"application-x-{typ}.svg", out / f"application-x-{typ}.png"):
                        old.unlink(missing_ok=True)
                    if scalable:
                        (out / f"application-x-{typ}.svg").write_text(art_svg(imgs[typ]))
                    else:
                        art_png(imgs[typ], size).save(out / f"application-x-{typ}.png")
            written[theme] = len(dirs)

        # hicolor: Xfce, GTK apps, and any theme without its own
        for size in (16, 22, 24, 32, 48, 64, 96, 128, 256):
            out = SHARE / "icons/hicolor" / f"{size}x{size}" / "mimetypes"
            out.mkdir(parents=True, exist_ok=True)
            for typ in logos:
                art_png(imgs[typ], size).save(out / f"application-x-{typ}.png")
        for old in glob.glob(str(SHARE / "icons/hicolor/scalable/mimetypes/application-x-pk*.svg")):
            os.unlink(old)  # the first version (KDE found the theme's page before it)
        written["hicolor"] = 9
    print("Packet Tracer file icons (" + ", ".join(logos) + ") in: " +
          ", ".join(f"{t} ({n} sizes)" for t, n in written.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

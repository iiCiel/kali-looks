#!/usr/bin/env python3
"""Document icons for Packet Tracer's files, in the style of each look: the icon theme's own
blank document page with Packet Tracer's file icon on it, as a Mac (or Windows) shows
documents. Packet Tracer only ships 48-pixel icons, blurry at desktop size; on the theme's
sharp page they stay small and crisp.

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
PAGE_NAMES = ("application-x-generic", "text-x-generic", "unknown", "application-octet-stream")
SKIP_THEMES = {"hicolor", "breeze", "breeze-dark", "oxygen", "oxygen-icons5", "Adwaita", "gnome"}
PLAIN_PAGE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<path d="M14 2h26l14 14v44a2 2 0 0 1-2 2H14a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="#fafafa" stroke="#c8c8c8"/>
<path d="M40 2v12a2 2 0 0 0 2 2h12" fill="#e9e9e9" stroke="#c8c8c8"/></svg>"""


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


def find_page(theme, dirs):
    """The theme's own blank document: (svg text) or (png path), the largest there is."""
    best = None
    for name in PAGE_NAMES:
        for sub, size, _ in sorted(dirs, key=lambda d: -d[1]):
            for b in ICON_BASES:
                for ext in ("svg", "png"):
                    p = b / theme / sub / f"{name}.{ext}"
                    if p.is_file():  # (a link to an existing file counts)
                        if ext == "svg":
                            return ("svg", p.read_text(errors="replace"))
                        best = best or ("png", p)
        if best:
            return best
    return best


# ---- drawing ------------------------------------------------------------------------------

def svg_body(svg):
    return svg[svg.index(">", svg.index("<svg")) + 1: svg.rindex("</svg>")]


def svg_viewbox(svg):
    import re
    m = re.search(r'viewBox="([^"]+)"', svg)
    return m.group(1) if m else "0 0 64 64"


def page_png(page, size):
    from PIL import Image
    kind, src = page
    if kind == "png":
        return Image.open(src).convert("RGBA").resize((size, size), Image.LANCZOS)
    if shutil.which("rsvg-convert"):
        r = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)], input=src.encode(), capture_output=True)
        if r.returncode == 0:
            return Image.open(io.BytesIO(r.stdout)).convert("RGBA")
    return page_png(("svg", PLAIN_PAGE), size) if src != PLAIN_PAGE else Image.new("RGBA", (size, size))


def icon_png(page, logo, size):
    from PIL import Image
    im = page_png(page, size)
    k = size / 64
    mark = logo.resize((max(1, round(32 * k)), max(1, round(32 * k))), Image.LANCZOS)
    im.alpha_composite(mark, (round(16 * k), round(22 * k)))
    return im


def icon_svg(page_svg, logo_path):
    vb = svg_viewbox(page_svg)
    x0, y0, w, h = (float(v) for v in vb.replace(",", " ").split())
    k = w / 64
    data = base64.b64encode(Path(logo_path).read_bytes()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="{vb}">' + svg_body(page_svg) +
            f'<image x="{x0 + 16 * k:g}" y="{y0 + 22 * k:g}" width="{32 * k:g}" height="{32 * k:g}" '
            f'xlink:href="data:image/png;base64,{data}"/></svg>\n')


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
            print("Packet Tracer document icons: none (Packet Tracer not found)")
            return 1
        imgs = {t: Image.open(p).convert("RGBA") for t, p in logos.items()}

        # every theme the looks use, in its own folders and page style
        for theme in themes_in_use():
            dirs = mime_dirs(theme_index(theme))
            page = find_page(theme, dirs) or ("svg", PLAIN_PAGE)
            for sub, size, scalable in dirs:
                out = SHARE / "icons" / theme / sub
                out.mkdir(parents=True, exist_ok=True)
                for typ in logos:
                    if scalable and page[0] == "svg":
                        (out / f"application-x-{typ}.svg").write_text(icon_svg(page[1], logos[typ]))
                    else:
                        icon_png(page, imgs[typ], size).save(out / f"application-x-{typ}.png")
            written[theme] = len(dirs)

        # hicolor: Xfce, GTK apps, and any theme without its own
        tahoe = find_page("MacTahoeLiquidKde-Icons", mime_dirs(theme_index("MacTahoeLiquidKde-Icons"))) \
            if theme_index("MacTahoeLiquidKde-Icons") else None
        page = tahoe or ("svg", PLAIN_PAGE)
        for size in (32, 48, 64, 96, 128, 256):
            out = SHARE / "icons/hicolor" / f"{size}x{size}" / "mimetypes"
            out.mkdir(parents=True, exist_ok=True)
            for typ in logos:
                icon_png(page, imgs[typ], size).save(out / f"application-x-{typ}.png")
        for old in glob.glob(str(SHARE / "icons/hicolor/scalable/mimetypes/application-x-pk*.svg")):
            os.unlink(old)  # the first version (KDE found the theme's page before it)
        written["hicolor"] = 6
    print("Packet Tracer document icons (" + ", ".join(logos) + ") in: " +
          ", ".join(f"{t} ({n} sizes)" for t, n in written.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

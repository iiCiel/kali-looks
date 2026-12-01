#!/usr/bin/env python3
"""Mac-style document icons for Packet Tracer's files: a blank page from your icon theme
(MacTahoe's in the macOS look) with Packet Tracer's own file icon on it, as a Mac shows
documents. Packet Tracer only ships 48-pixel icons, which look blurry at desktop size; on
a sharp page they stay small and crisp. Written as PNGs (32-256 px): Plasma's SVG renderer
leaves out pictures embedded in an SVG, so an SVG icon showed a blank page.

The artwork comes from your installed Packet Tracer (its AppImage, or the icons its
installer put in hicolor), so none of Cisco's artwork is kept in this repo.

  make-icons.py [Packet Tracer AppImage]   writes ~/.local/share/icons/hicolor/<size>/mimetypes/
"""
import glob
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
HICOLOR = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share") / "icons/hicolor"
SIZES = (32, 48, 64, 96, 128, 256)
# file type -> Packet Tracer's own art for it
TYPES = {"pkt": "pkt.png", "pka": "pka.png", "pkz": "pkz.png", "pks": "pkt.png", "pksz": "pksz.png"}
PAGES = [  # the theme's blank document, first found
    HOME / ".local/share/icons/MacTahoeLiquidKde-Icons/mimes@2x/scalable/application-x-generic.svg",
    Path("/usr/share/icons/MacTahoeLiquidKde-Icons/mimes@2x/scalable/application-x-generic.svg"),
    Path("/usr/share/icons/WhiteSur/mimes/scalable/application-x-generic.svg"),
]
PLAIN_PAGE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<path d="M14 2h26l14 14v44a2 2 0 0 1-2 2H14a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="#fafafa" stroke="#c8c8c8"/>
<path d="M40 2v12a2 2 0 0 0 2 2h12" fill="#e9e9e9" stroke="#c8c8c8"/></svg>"""


def art_from_appimage(appimage, tmp):
    """Packet Tracer's opt/pt/art/*.png out of its AppImage."""
    if not appimage or not os.access(appimage, os.X_OK):
        return {}
    off = subprocess.run([appimage, "--appimage-offset"], capture_output=True, text=True).stdout.strip()
    names = [f"opt/pt/art/{n}" for n in set(TYPES.values())]
    if off.isdigit() and shutil.which("unsquashfs"):
        subprocess.run(["unsquashfs", "-o", off, "-d", f"{tmp}/x", "-f", appimage, *names],
                       capture_output=True)
    else:
        for n in names:
            subprocess.run([appimage, "--appimage-extract", n], cwd=tmp, capture_output=True)
    found = {}
    for n in set(TYPES.values()):
        for p in (Path(tmp) / "x" / "opt/pt/art" / n, Path(tmp) / "squashfs-root/opt/pt/art" / n):
            if p.is_file():
                found[n] = p
    return found


def render_page(svg_text, size):
    """The theme's page as a PNG of size x size (rsvg-convert, else a plain drawn page)."""
    from PIL import Image
    if shutil.which("rsvg-convert"):
        r = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)],
                           input=svg_text.encode(), capture_output=True)
        if r.returncode == 0:
            return Image.open(io.BytesIO(r.stdout)).convert("RGBA")
    from PIL import ImageDraw
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    k = size / 64
    ImageDraw.Draw(im).rounded_rectangle([12 * k, 2 * k, 52 * k, 62 * k], radius=3 * k,
                                         fill=(250, 250, 250, 255), outline=(200, 200, 200, 255))
    return im


def main():
    from PIL import Image
    appimage = sys.argv[1] if len(sys.argv) > 1 else next(iter(glob.glob("/opt/pt/packettracer*.AppImage")), "")
    page = next((p.read_text() for p in PAGES if p.is_file()), PLAIN_PAGE)
    pages = {size: render_page(page, size) for size in SIZES}
    made = []
    with tempfile.TemporaryDirectory() as tmp:
        art = art_from_appimage(appimage, tmp)
        for typ, png in TYPES.items():
            src = art.get(png)
            if src is None:  # what Packet Tracer's installer put in hicolor
                for cand in (f"/usr/share/icons/hicolor/48x48/mimetypes/application-x-{typ}.png",
                             "/usr/share/icons/hicolor/48x48/mimetypes/application-x-pkt.png"):
                    if os.path.isfile(cand):
                        src = Path(cand)
                        break
            if src is None:
                continue
            logo = Image.open(src).convert("RGBA")
            for size in SIZES:
                k = size / 64
                icon = pages[size].copy()
                mark = logo.resize((round(32 * k), round(32 * k)), Image.LANCZOS)
                icon.alpha_composite(mark, (round(16 * k), round(22 * k)))
                out = HICOLOR / f"{size}x{size}" / "mimetypes"
                out.mkdir(parents=True, exist_ok=True)
                icon.save(out / f"application-x-{typ}.png")
            old = HICOLOR / "scalable/mimetypes" / f"application-x-{typ}.svg"
            if old.exists():
                old.unlink()  # the first version (blank in Plasma)
            made.append(typ)
    print("Packet Tracer document icons:", ", ".join(made) or "none (Packet Tracer not found)")
    return 0 if made else 1


if __name__ == "__main__":
    sys.exit(main())

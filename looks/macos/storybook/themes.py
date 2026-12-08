"""kali-looks Storybook: storybook copies of Tahoe's window decoration and Plasma style.

Both are made from the installed Tahoe ones (so a Tahoe update comes through), with the
colors swapped: cream title bars and popups, plum accents, soft rose/peach/sage window
buttons, plum-tinted shadows. Named StorybookLiquidKde-Light / -Dark.
"""
import gzip
import hashlib
import re
import shutil
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
AURORAE = HOME / ".local/share/aurorae/themes"
PLASMA = HOME / ".local/share/plasma/desktoptheme"
STAMP = ".kali-looks-storybook"

# --- window decoration (title bar, buttons, frame, shadow) -----------------------------------
DECOR = {
    "Light": {
        "#ffffff": "#fbf3e6", "#f2f2f2": "#f6ebdc",                 # title bar, inactive
        "#000000": "#3b2763",                                       # frame line and shadow: plum
        "#fe6254": "#f2a2b0", "#cb4e43": "#c7768a",                 # close: rose
        "#fdc92d": "#ffd39a", "#caa124": "#d59d58",                 # minimize: peach
        "#28d33f": "#a9d6a0", "#20a932": "#6ea36a",                 # zoom: sage
        "#cecece": "#eadcc8", "#bababa": "#cdb9a0",                 # buttons of a window in the back
    },
    "Dark": {
        "#242424": "#2a223a", "#333333": "#3a2f4e", "#363636": "#3e3253",
        "#000000": "#140c20",
        "#e9524a": "#e88d9e", "#f1ae1b": "#f0bb7c", "#59c837": "#94c98b",
        "#5d5d5d": "#5e4d78",
    },
}
DECOR_TEXT = {
    "Light": {"ActiveTextColor": "59,39,99", "InactiveTextColor": "122,100,136"},
    "Dark": {"ActiveTextColor": "246,236,226", "InactiveTextColor": "184,168,196"},
}

# --- Plasma style (menu bar popups, Control Center frame, tooltips, dialogs, dock glass) -----
BLUES = ["#0860f2", "#3daee9", "#4b91f7", "#367af6", "#547fde", "#3a6cd9", "#1e92ff",
         "#93cee9", "#3daee6", "#0099e5", "#1d99f3"]
PLASMA_SWAPS = {
    "Light": {**{b: "#6b4fa0" for b in BLUES}, "#93cee9": "#d7c6ee",
              "#ffffff": "#fff6ea", "#eff0f1": "#fbf3e6", "#f2f2f2": "#f6ebdc", "#fcfcfc": "#fffbf4"},
    "Dark": {**{b: "#b79ce6" for b in BLUES},
             "#000000": "#1e1530", "#1d1d1f": "#241c32", "#232629": "#2a223a", "#31363b": "#3a2f4e",
             "#363636": "#3e3253", "#dfdfdf": "#f0e4da"},
}

HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def swap_colors(text, swaps):
    low = {k.lower(): v for k, v in swaps.items()}
    return HEX.sub(lambda m: low.get(m.group(0).lower(), m.group(0)), text)


def _hash(src, extra):
    h = hashlib.sha1(repr(extra).encode())
    h.update((HERE / "themes.py").read_bytes())
    for f in sorted(src.rglob("*")):
        if f.is_file():
            h.update(str(f.relative_to(src)).encode()); h.update(f.read_bytes())
    return h.hexdigest()


def _copy(src, dst, swaps, old_name, new_name, rc_colors=None):
    want = _hash(src, (swaps, rc_colors))
    if (dst / STAMP).is_file() and (dst / STAMP).read_text() == want:
        return False
    shutil.rmtree(dst, ignore_errors=True)
    for f in src.rglob("*"):
        rel = f.relative_to(src)
        out = dst / str(rel).replace(old_name, new_name)
        if f.is_dir():
            out.mkdir(parents=True, exist_ok=True)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        data = f.read_bytes()
        if f.suffix == ".svgz":
            text = gzip.decompress(data).decode("utf-8", "replace")
            out.write_bytes(gzip.compress(swap_colors(text, swaps).encode()))
        elif f.suffix == ".svg":
            out.write_text(swap_colors(data.decode("utf-8", "replace"), swaps))
        elif f.suffix in (".json", ".desktop") or f.name.endswith("rc"):
            text = data.decode("utf-8", "replace").replace(old_name, new_name)
            text = text.replace("MacTahoeLiquidKde", "StorybookLiquidKde")
            if rc_colors and f.name.endswith("rc"):
                for k, v in rc_colors.items():
                    text = re.sub(rf"(?m)^{k}=.*$", f"{k}={v}", text)
            out.write_text(text)
        else:
            out.write_bytes(data)
    (dst / STAMP).write_text(want)
    return True


def build():
    made = []
    for v in ("Light", "Dark"):
        src = AURORAE / f"MacTahoeLiquidKde-{v}"
        if src.is_dir() and _copy(src, AURORAE / f"StorybookLiquidKde-{v}", DECOR[v],
                                  f"MacTahoeLiquidKde-{v}", f"StorybookLiquidKde-{v}", DECOR_TEXT[v]):
            made.append(f"title bars ({v.lower()})")
        src = PLASMA / f"MacTahoeLiquidKde-{v}"
        if src.is_dir() and _copy(src, PLASMA / f"StorybookLiquidKde-{v}", PLASMA_SWAPS[v],
                                  f"MacTahoeLiquidKde-{v}", f"StorybookLiquidKde-{v}"):
            made.append(f"Plasma style ({v.lower()})")
    return made


def remove():
    for base in (AURORAE, PLASMA):
        for v in ("Light", "Dark"):
            d = base / f"StorybookLiquidKde-{v}"
            if (d / STAMP).is_file():
                shutil.rmtree(d, ignore_errors=True)

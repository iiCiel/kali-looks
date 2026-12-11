"""kali-looks skins: a skin's copies of Tahoe's window decoration and Plasma style.

Both are made from the installed Tahoe ones (so a Tahoe update comes through), with the
skin's colors swapped in (skin.py: DECOR, DECOR_TEXT, PLASMA_SWAPS). Named
<PREFIX>LiquidKde-Light / -Dark (StorybookLiquidKde-Light, AdventureLiquidKde-Dark...).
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

HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def swap_colors(text, swaps):
    low = {k.lower(): v for k, v in swaps.items()}
    return HEX.sub(lambda m: low.get(m.group(0).lower(), m.group(0)), text)


def stamp(S):
    return f".kali-looks-{S.NAME}"


def _hash(src, extra):
    h = hashlib.sha1(repr(extra).encode())
    h.update((HERE / "themes.py").read_bytes())
    for f in sorted(src.rglob("*")):
        if f.is_file():
            h.update(str(f.relative_to(src)).encode()); h.update(f.read_bytes())
    return h.hexdigest()


def _copy(S, src, dst, swaps, old_name, new_name, rc_colors=None):
    want = _hash(src, (swaps, rc_colors))
    if (dst / stamp(S)).is_file() and (dst / stamp(S)).read_text() == want:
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
            text = text.replace("MacTahoeLiquidKde", f"{S.PREFIX}LiquidKde")
            if rc_colors and f.name.endswith("rc"):
                for k, v in rc_colors.items():
                    text = re.sub(rf"(?m)^{k}=.*$", f"{k}={v}", text)
            out.write_text(text)
        else:
            out.write_bytes(data)
    (dst / stamp(S)).write_text(want)
    return True


def build(S):
    made = []
    for v in ("Light", "Dark"):
        name = f"{S.PREFIX}LiquidKde-{v}"
        src = AURORAE / f"MacTahoeLiquidKde-{v}"
        if src.is_dir() and _copy(S, src, AURORAE / name, S.DECOR[v],
                                  f"MacTahoeLiquidKde-{v}", name, S.DECOR_TEXT[v]):
            made.append(f"title bars ({v.lower()})")
        src = PLASMA / f"MacTahoeLiquidKde-{v}"
        if src.is_dir() and _copy(S, src, PLASMA / name, S.PLASMA_SWAPS[v],
                                  f"MacTahoeLiquidKde-{v}", name):
            made.append(f"Plasma style ({v.lower()})")
    return made


def remove(S):
    for base in (AURORAE, PLASMA):
        for v in ("Light", "Dark"):
            d = base / f"{S.PREFIX}LiquidKde-{v}"
            if (d / stamp(S)).is_file():
                shutil.rmtree(d, ignore_errors=True)

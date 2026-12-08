#!/usr/bin/env python3
"""Cuts a ChatGPT sticker sheet (a grid of spot illustrations on plain cream) into
transparent PNGs. Only the background that touches a cell's edge goes, so cream or white
inside a drawing stays.

  cut-stickers.py sheet.png 3x2 name1,...,name6 outdir [size]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

sheet, grid, names, out = sys.argv[1:5]
size = int(sys.argv[5]) if len(sys.argv) > 5 else 360
cols, rows = (int(n) for n in grid.split("x"))
names = names.split(",")
img = Image.open(sheet).convert("RGB")
a = np.asarray(img).astype(int)
# the sheet's background: the median of its border
border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
bg = np.median(border, axis=0)
near = np.abs(a - bg).sum(axis=2) < 38
# background = near-background pixels connected to the outside
lab, _ = ndimage.label(near)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
outside = np.isin(lab, list(edge))
alpha = np.where(outside, 0, 255).astype(np.uint8)
mask = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8))
rgba = img.copy()
rgba.putalpha(mask)
H, W = alpha.shape
Path(out).mkdir(parents=True, exist_ok=True)
for i, name in enumerate(names):
    r, c = divmod(i, cols)
    box = (c * W // cols, r * H // rows, (c + 1) * W // cols, (r + 1) * H // rows)
    cell = rgba.crop(box)
    sub = np.asarray(cell)[:, :, 3] > 8
    # keep the biggest drawing in the cell plus anything close to it (sparkles, wave lines)
    lab2, n = ndimage.label(ndimage.binary_dilation(sub, iterations=14))
    if n:
        sizes = ndimage.sum(sub, lab2, range(1, n + 1))
        keep = lab2 == (int(np.argmax(sizes)) + 1)
        arr = np.asarray(cell).copy()
        arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
        cell = Image.fromarray(arr)
    cell = cell.crop(cell.getbbox())
    cell.thumbnail((size, size), Image.LANCZOS)
    pad = Image.new("RGBA", (cell.width + 8, cell.height + 8), (0, 0, 0, 0))
    pad.paste(cell, (4, 4))
    pad.save(Path(out) / f"{name}.png", optimize=True)
    print(name, pad.size)

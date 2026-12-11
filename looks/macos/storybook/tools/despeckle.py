#!/usr/bin/env python3
"""Removes the little specks a parchment-grain sheet background leaves around a cut
picture: separate bits smaller than MIN pixels go, and the picture is cropped to what is left.  despeckle.py file.png...  """
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
MIN = 250
for f in sys.argv[1:]:
    im = Image.open(f).convert("RGBA")
    a = np.asarray(im).copy()
    solid = a[:, :, 3] > 24
    lab, n = ndimage.label(solid)
    if n:
        sizes = ndimage.sum(solid, lab, range(1, n + 1))
        small = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s < MIN])
        # faint pixels touching only background go too
        a[:, :, 3] = np.where(small, 0, a[:, :, 3])
        a[:, :, 3] = np.where(a[:, :, 3] <= 24, 0, a[:, :, 3])
    out = Image.fromarray(a)
    box = out.getbbox()                 # and the picture fills its square again
    if box:
        out = out.crop(box)
        pad = Image.new("RGBA", (out.width + 8, out.height + 8), (0, 0, 0, 0))
        pad.paste(out, (4, 4))
        out = pad
    out.save(f, optimize=True)

"""Make the 3 boiling white sticker outlines for the S1 intro from a background-removed cut-out.
Usage: python3 tools/make-outlines.py <project>/assets/img/<cutout>.png <project>/assets/img
Writes outline_0.png, outline_1.png, outline_2.png (1080x1920 RGBA, white, alpha = outline).
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

cut, outdir = sys.argv[1], sys.argv[2]
a = Image.open(cut).split()[-1].point(lambda v: 255 if v > 110 else 0)
d = a.filter(ImageFilter.MaxFilter(29))  # ~14 px outline around the body
rng = np.random.default_rng(7)  # fixed seed so the outlines are reproducible
for k in range(3):
    b = np.asarray(d.filter(ImageFilter.GaussianBlur(7)), dtype=np.float32)
    n = Image.fromarray((rng.random((60, 34)) * 255).astype(np.uint8)).resize((1080, 1920), Image.BICUBIC)
    n = (np.asarray(n, dtype=np.float32) - 128) * 0.9
    m = ((b + n) > 128).astype(np.uint8) * 255
    o = Image.new("RGBA", (1080, 1920), (255, 255, 255, 0))
    o.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(0.8)))
    o.save(f"{outdir}/outline_{k}.png", optimize=True)
print("ok")

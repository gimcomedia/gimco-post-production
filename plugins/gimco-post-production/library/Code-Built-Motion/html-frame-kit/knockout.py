"""html-frame-kit · knockout.py — يخصم ماتّ الشخص من ألفا باس النص (النص يبقى ورا الشخص).
  python knockout.py TEXT_DIR MATTE_DIR        (أسماء الفريمات نفسها، PNG)"""
import sys, glob, os, numpy as np
from PIL import Image
td, md = sys.argv[1], sys.argv[2]
for f in sorted(glob.glob(os.path.join(md, '*.png'))):
    n = os.path.basename(f); m = np.array(Image.open(f).convert('RGBA'))[..., 3].astype(np.float32) / 255
    t = np.array(Image.open(os.path.join(td, n)).convert('RGBA')).astype(np.float32)
    t[..., 3] *= (1 - m); Image.fromarray(t.astype('uint8')).save(os.path.join(td, n))
print('knockout done')

"""html-frame-kit · logo_darkmode.py — نسخة لوجو للخلفية الغامقة: الأيقونة بألوانها الأصلية، والكلام بس يتقلب فاتح.
  python logo_darkmode.py LOGO.png OUT.png [--text F5F2EB] [--split auto|PX]
بيلاقي الأيقونة أوتوماتيك (من الشمال لحد أول فراغ ≥ 8px)، أو ادّي --split بعرض الأيقونة بالبكسل.
الحروف الشفافة جوه الأيقونة بتتملي بلون الكلام (الأيقونة بتتركب على الفاتح)."""
import argparse, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--text', default='F5F2EB'); ap.add_argument('--split', default='auto')
a = ap.parse_args(); col = np.array([int(a.text[i:i + 2], 16) for i in (0, 2, 4)], float)
im = np.array(Image.open(a.inp).convert('RGBA')).astype(float); al = im[..., 3] / 255; m = al > .5; H, W = al.shape
if a.split == 'auto':
    occ = m.any(0); xs = np.where(occ)[0]; x0 = xs.min(); x1 = xs.max(); run = 0
    for x in range(x0, W):  # حافة الأيقونة = أول فراغ عرضه ≥ 8px بعد بدايتها (المسافات جوه الأيقونة أصغر)
        run = run + 1 if not occ[x] else 0
        if run >= 8: x1 = x - run; break
    ys = np.where(m[:, x0:x1 + 1].any(1))[0]; y0, y1 = ys.min(), ys.max()
else:
    x0, x1 = 0, int(a.split); ys = np.where(m[:, :x1].any(1))[0]; y0, y1 = ys.min(), ys.max()
out = im.copy(); out[:, x1 + 1:, :3] = col
ba = al[y0:y1 + 1, x0:x1 + 1][..., None]
out[y0:y1 + 1, x0:x1 + 1, :3] = im[y0:y1 + 1, x0:x1 + 1, :3] * ba + col * (1 - ba); out[y0:y1 + 1, x0:x1 + 1, 3] = 255
Image.fromarray(out.clip(0, 255).astype('uint8')).save(a.out); print('icon box', (x0, y0, x1, y1), '— افحصه على غامق قبل الاستخدام')

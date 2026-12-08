"""html-frame-kit · cutout.py — عزل شخص/عنصر بـ rembg بحافة نضيفة + شيت فحص.
  python cutout.py IN.jpg OUT.png --box 0,0.2,1,0.9 --height 1100
--box نسب (x0,y0,x1,y1) للكروب قبل العزل: سيب هامش من كل ناحية (الراس والرجلين ما يتقصوش).
بيشيل الجزر الصغيرة (أكبر مكوّن + أي مكوّن ≥ 8% منه)، ويقص على الحدود، ويطلع OUT_check.jpg على فاتح وغامق."""
import argparse, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--box', default='0,0,1,1'); ap.add_argument('--height', type=int, default=1100); ap.add_argument('--model', default='isnet-general-use')
a = ap.parse_args(); b = [float(v) for v in a.box.split(',')]
i = Image.open(a.inp).convert('RGB'); w, h = i.size
c = i.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))
r = np.array(remove(c, session=new_session(a.model))); al = r[..., 3]
num, lab, st, _ = cv2.connectedComponentsWithStats((al > 40).astype('uint8'), 8)
if num > 2:
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = (st[lab, cv2.CC_STAT_AREA] > 0.08 * st[big, cv2.CC_STAT_AREA]) & (lab > 0)
    r[..., 3] = np.where(keep, al, 0)
ys, xs = np.where(r[..., 3] > 20); o = Image.fromarray(r).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
o = o.resize((round(o.width * a.height / o.height), a.height), Image.LANCZOS); o.save(a.out)
sheet = Image.new('RGB', (o.width * 2 + 20, o.height), (128, 128, 128))
for k, col in enumerate([(245, 242, 235), (13, 17, 15)]):
    bg = Image.new('RGBA', o.size, col + (255,)); bg.alpha_composite(o); sheet.paste(bg.convert('RGB'), (k * (o.width + 20), 0))
sheet.save(a.out.rsplit('.', 1)[0] + '_check.jpg', quality=85); print(a.out, o.size, '— افحص الشيت: راس، إيدين، رجلين، بقايا خلفية')

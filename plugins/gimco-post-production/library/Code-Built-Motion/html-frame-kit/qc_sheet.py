"""html-frame-kit · qc_sheet.py — شيت فحص من الملف المتصدّر (مش البريفيو).
  python qc_sheet.py VIDEO.mp4 OUT.jpg [--every 0.7] [--around 3.1,8.4 ...]
--around: أوقات انتقالات؛ بياخد الفريم قبلها وبعدها و3 فريمات جوه الستارة. عليه خطوط الـ safe zone (فوق 14%، تحت 18%، يمين 12%)."""
import argparse, subprocess, json
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument('vid'); ap.add_argument('out'); ap.add_argument('--every', type=float, default=.7); ap.add_argument('--around', default='')
a = ap.parse_args()
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.vid], capture_output=True, text=True).stdout)
ts = [round(i * a.every, 2) for i in range(int(d / a.every))]
for c in [float(x) for x in a.around.split(',') if x]: ts += [c - .1, c + .1, c + .25, c + .4, c + .8]
ts = sorted(set(t for t in ts if 0 <= t < d)); th = []
for t in ts:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', a.vid, '-frames:v', '1', '-vf', 'scale=216:384', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(raw) < 216 * 384 * 3: continue
    im = Image.frombytes('RGB', (216, 384), raw); g = ImageDraw.Draw(im)
    for y in (384 * .14, 384 * .82): g.line([(0, y), (216, y)], fill=(255, 0, 255))
    g.line([(216 * .88, 0), (216 * .88, 384)], fill=(255, 0, 255)); g.text((3, 3), f'{t:.2f}', fill=(255, 255, 0)); th.append(im)
cols = 12; rows = (len(th) + cols - 1) // cols; s = Image.new('RGB', (cols * 218, rows * 386), 'gray')
for k, im in enumerate(th): s.paste(im, (k % cols * 218, k // cols * 386))
s.save(a.out, quality=84); print(a.out, len(th), 'frames')

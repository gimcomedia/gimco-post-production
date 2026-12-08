"""html-frame-kit · vo_tools.py — أدوات الفويس أوفر.
  python vo_tools.py words VO.wav OUT.json            توقيت الكلمات (faster-whisper، عربي)
  python vo_tools.py tighten VO.wav OUT.wav [--keep 0.28 --min 0.32]   شد الوقفات الطويلة بس (من غير تغيير سرعة)
  python vo_tools.py f0 VO.wav                         طبقة الصوت التقريبية (قياس، مش حكم على العمق)
الصوت بيتفك بـ ffmpeg لـ f32le (Whisper بيفشل أحيانًا يفك WAV لوحده)."""
import sys, json, subprocess, argparse, numpy as np
def load(f, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(sr), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('inp'); ap.add_argument('out', nargs='?')
ap.add_argument('--keep', type=float, default=0.28); ap.add_argument('--min', type=float, default=0.32); ap.add_argument('--model', default='small')
a = ap.parse_args()
if a.cmd == 'words':
    from faster_whisper import WhisperModel
    x = load(a.inp, 16000); segs, _ = WhisperModel(a.model, device='cpu', compute_type='int8').transcribe(x, language='ar', word_timestamps=True)
    ws = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in segs for w in s.words]
    json.dump(ws, open(a.out, 'w'), ensure_ascii=False); print(' | '.join(f'{w[0]} {w[2]}' for w in ws))
elif a.cmd == 'tighten':
    sr = 48000; x = load(a.inp, sr); win = int(.02 * sr); n = len(x) // win
    db = 20 * np.log10(np.sqrt((x[:n * win].reshape(n, win) ** 2).mean(1) + 1e-12)); sil = db < db.max() - 42
    runs, i = [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if (j - i) * win / sr > a.min: runs.append((i * win / sr, j * win / sr))
            i = j
        else: i += 1
    out, pos, fd = [], 0, int(.008 * sr)
    for s, e in runs:
        if s < .05: cs, ce = 0, int(max(0, e - .05) * sr)
        elif e > len(x) / sr - .1: cs, ce = int((s + .3) * sr), len(x)
        else: cs, ce = int((s + a.keep / 2) * sr), int((e - a.keep / 2) * sr)
        seg = x[pos:cs].copy()
        if len(seg) > fd: seg[-fd:] *= np.linspace(1, 0, fd)
        if out and len(seg) > fd: seg[:fd] *= np.linspace(0, 1, fd)
        out.append(seg); pos = ce
    if pos < len(x): seg = x[pos:].copy(); seg[:fd] *= np.linspace(0, 1, fd); out.append(seg)
    y = np.concatenate(out); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', a.out], input=y.astype(np.float32).tobytes(), check=True)
    print(f'{len(x) / sr:.2f}s -> {len(y) / sr:.2f}s')
elif a.cmd == 'f0':
    sr = 16000; x = load(a.inp, sr); f0 = []
    for i in range(0, len(x) - 800, 400):
        fr = x[i:i + 800]
        if np.sqrt((fr ** 2).mean()) < .02: continue
        fr = fr - fr.mean(); ac = np.correlate(fr, fr, 'full')[799:]; lo, hi = sr // 300, sr // 60; k = lo + np.argmax(ac[lo:hi])
        if ac[k] > .4 * ac[0]: f0.append(sr / k)
    print('median F0 ≈', round(float(np.median(f0)), 1), 'Hz')

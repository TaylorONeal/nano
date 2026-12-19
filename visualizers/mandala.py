#!/usr/bin/env python3
"""Audio-reactive mandala / sacred-geometry visualizer for the iPod nano 3G.

Usage: python3 mandala.py <input-audio> <output.m4v> [--sutras sutras.tsv] [--fps 30]
Needs: ffmpeg on PATH, numpy, pillow  (pip3 install numpy pillow)
Output: 320x240 H.264 Constrained Baseline 3.0 ~1.2 Mbps + AAC-LC 160k (.m4v), nano 3G safe.

Layers (center out): bindu dot, Sri Yantra-style interlocked triangles (counter-rotating),
Flower of Life circles (slow spin, breathe with bass), lotus petals (length = bass, count 8/12/16
shifting with the music), outer ring of dots (sparkle = highs). Optional kinetic sutra cards (sutras.tsv):
every 30 s the mandala calms behind a gold frame while the Devanagari wipes in, the
transliteration tightens into place and the English rises in word by word.
"""
import argparse, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, SS = 320, 240, 2  # draw at 2x then downsample for smooth lines
PAL = [(255, 170, 40), (255, 70, 140), (140, 110, 255), (60, 220, 200), (255, 230, 150)]
BG = (14, 8, 34)

def load_audio(path, sr=22050):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), sr

def bands(x, sr, fps):
    hop = sr // fps; n = len(x) // hop; win = 2048
    xs = np.pad(x, (0, win)); freqs = np.fft.rfftfreq(win, 1 / sr)
    edges = [(20, 150), (150, 2000), (2000, 9000)]
    out = np.zeros((n, 3), np.float32)
    w = np.hanning(win)
    for i in range(n):
        spec = np.abs(np.fft.rfft(xs[i * hop:i * hop + win] * w))
        for j, (a, b) in enumerate(edges):
            out[i, j] = spec[(freqs >= a) & (freqs < b)].mean()
    out = np.log1p(out)
    for j in range(3):  # normalise each band to 0..1 with a rolling-ish percentile
        lo, hi = np.percentile(out[:, j], 5), np.percentile(out[:, j], 98)
        out[:, j] = np.clip((out[:, j] - lo) / max(hi - lo, 1e-6), 0, 1)
    sm = out.copy()  # attack fast, release slow
    for i in range(1, n):
        sm[i] = np.where(out[i] > sm[i - 1], out[i], sm[i - 1] * 0.88 + out[i] * 0.12)
    return sm


HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
FD = HERE + "/fonts/"
GOLD, GOLD_DIM, INK = (236, 196, 112), (150, 118, 62), (10, 6, 24)
CARD_CYC, CARD_LEN = 30.0, 17.0  # a sutra card every 30 s, on screen for 17 s

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def fit(text, path, size, maxw, maxlines=2):
    """Shrink until the text wraps into maxlines lines no wider than maxw. Returns (font, lines)."""
    while size > 8:
        f = ImageFont.truetype(path, size); words = text.split(); lines = [""]
        for w_ in words:
            trial = (lines[-1] + " " + w_).strip()
            if f.getlength(trial) <= maxw or not lines[-1]: lines[-1] = trial
            else: lines.append(w_)
        if len(lines) <= maxlines and all(f.getlength(l) <= maxw for l in lines): return f, lines
        size -= 1
    return ImageFont.truetype(path, 8), [text]

def draw_card(img, ph, row):
    """Kinetic sutra card at supersampled resolution. ph = seconds into the card."""
    num, deva, iast, eng = row; S = SS; Wd, Hd = img.size
    out = ease((CARD_LEN - ph) / 1.2); inn = ease(ph / 1.0); a = min(out, inn)
    if a <= 0: return img
    # 1) calm the mandala: dim and blur behind a dark panel so nothing fights the text
    calm = img.filter(ImageFilter.GaussianBlur(5 * S))
    calm = Image.blend(calm, Image.new("RGB", img.size, INK), 0.72)
    img = Image.blend(img, calm, a)
    d = ImageDraw.Draw(img)
    mx = 16 * S
    # 2) thin gold frame with corner lotus dots, drawn in from the corners
    k = ease((ph - 0.2) / 1.2)
    col = tuple(int(c * a) for c in GOLD_DIM)
    for (x0, y0, dx, dy) in [(mx, mx, 1, 1), (Wd - mx, mx, -1, 1), (mx, Hd - mx, 1, -1), (Wd - mx, Hd - mx, -1, -1)]:
        d.line([(x0, y0), (x0 + dx * (Wd / 2 - mx) * k, y0)], fill=col, width=1)
        d.line([(x0, y0), (x0, y0 + dy * (Hd / 2 - mx) * k)], fill=col, width=1)
        r = 2 * S; d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=tuple(int(c * a) for c in GOLD))
    # 3) sutra number, letter-spaced
    fnum = ImageFont.truetype(FD + "CormorantGaramond-Regular.ttf", 11 * S)
    lab = " ".join("YOGA SUTRA " + num)
    d.text(((Wd - d.textlength(lab, font=fnum)) / 2, 34 * S), lab, font=fnum, fill=tuple(int(c * a * ease((ph - 0.4) / 1)) for c in GOLD_DIM))
    maxw = Wd - 2 * mx - 20 * S
    # 4) Devanagari, revealed by a soft left-to-right wipe (keeps the conjuncts intact)
    fdv, dlines = fit(deva, FD + "NotoSerifDevanagari-Light.ttf", 24 * S, maxw)
    y = 58 * S; lh = int(fdv.size * 1.45)
    layer = Image.new("L", img.size, 0); ld = ImageDraw.Draw(layer)
    for l in dlines:
        ld.text(((Wd - ld.textlength(l, font=fdv)) / 2, y), l, font=fdv, fill=255); y += lh
    prog = ease((ph - 0.6) / 2.6)
    ramp = np.clip((np.arange(Wd)[None, :] - (prog * (Wd + 60 * S) - 30 * S)) / (-30 * S), 0, 1).astype(np.float32)
    m = (np.asarray(layer, np.float32) * ramp * a).astype(np.uint8)
    img.paste(Image.new("RGB", img.size, GOLD), (0, 0), Image.fromarray(m))
    y += 4 * S
    # 5) transliteration: tracking tightens from wide to normal as it fades in
    fia, ilines = fit(iast, FD + "CormorantGaramond-Light.ttf", 13 * S, maxw)
    q = ease((ph - 3.0) / 1.6); sp = (1 - q) * 6 * S
    for l in ilines:
        wl = sum(fia.getlength(ch) for ch in l) + sp * (len(l) - 1); x = (Wd - wl) / 2
        for ch in l:
            if q * a < 0.03: break
            d.text((x, y), ch, font=fia, fill=tuple(int(c * a * q) for c in GOLD)); x += fia.getlength(ch) + sp
        y += int(fia.size * 1.3)
    y += 8 * S
    # 6) English, word by word: each rises 5px and fades in
    fen, elines = fit(eng, FD + "CormorantGaramond-Regular.ttf", 17 * S, maxw)
    wi = 0
    for l in elines:
        ws = l.split(" "); total = fen.getlength(l); x = (Wd - total) / 2
        for w_ in ws:
            wq = ease((ph - 4.8 - wi * 0.32) / 0.6)
            if wq * a > 0.03: d.text((x, y + (1 - wq) * 5 * S), w_, font=fen, fill=tuple(int(c * a * wq) for c in (255, 238, 205)))
            x += fen.getlength(w_ + " "); wi += 1
        y += int(fen.size * 1.3)
    return img

def lerp(c1, c2, t): return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))

def frame(t, b, m, h, card=None):
    S = SS; img = Image.new("RGB", (W * S, H * S), BG); d = ImageDraw.Draw(img)
    cx, cy = W * S / 2, H * S / 2 - 6 * S
    hue = (t * 0.05) % len(PAL); ci = int(hue); ct = hue - ci
    c_main = lerp(PAL[ci], PAL[(ci + 1) % len(PAL)], ct)
    c_alt = lerp(PAL[(ci + 2) % len(PAL)], PAL[(ci + 3) % len(PAL)], ct)
    R = 82 * S * (0.92 + 0.12 * b)
    # outer dot ring (highs sparkle)
    nd = 48
    for k in range(nd):
        a = 2 * math.pi * k / nd - t * 0.15
        r = R * 1.18 + 3 * S * math.sin(k * 3 + t * 4) * h
        s = (1.2 + 2.2 * h * (0.5 + 0.5 * math.sin(k * 1.7 + t * 9))) * S
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse([x - s, y - s, x + s, y + s], fill=lerp(c_alt, (255, 255, 255), h * 0.6))
    # lotus petals
    npet = [8, 12, 16][int(t / 16) % 3]
    for layer, (rad, col) in enumerate([(R, c_main), (R * 0.72, c_alt)]):
        L = rad * (0.55 + 0.45 * (b if layer == 0 else m))
        for k in range(npet):
            a = 2 * math.pi * k / npet + t * (0.12 if layer else -0.08) + (math.pi / npet if layer else 0)
            pts = []
            for u in np.linspace(0, 1, 14):
                rr = rad * 0.35 + L * u
                ww = math.sin(math.pi * u) * (math.pi / npet) * 0.85
                pts.append((cx + rr * math.cos(a + ww), cy + rr * math.sin(a + ww)))
            for u in np.linspace(1, 0, 14):
                rr = rad * 0.35 + L * u
                ww = -math.sin(math.pi * u) * (math.pi / npet) * 0.85
                pts.append((cx + rr * math.cos(a + ww), cy + rr * math.sin(a + ww)))
            d.line(pts + [pts[0]], fill=col, width=max(1, S))
    # flower of life (7 circles + ring), breathing
    fr = R * 0.28 * (0.9 + 0.2 * b); rot = t * 0.1
    centers = [(0, 0)] + [(fr * math.cos(rot + k * math.pi / 3), fr * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    for (ox, oy) in centers:
        d.ellipse([cx + ox - fr, cy + oy - fr, cx + ox + fr, cy + oy + fr], outline=lerp(c_main, (255, 255, 255), 0.35), width=max(1, S))
    d.ellipse([cx - 2 * fr, cy - 2 * fr, cx + 2 * fr, cy + 2 * fr], outline=c_alt, width=S)
    # interlocked triangles (yantra-style), counter-rotating, mids drive spread
    for k in range(5):
        tr = fr * (0.55 + 0.25 * k / 4) * (0.9 + 0.25 * m)
        a0 = (-t * 0.2 if k % 2 else t * 0.2) + (0 if k % 2 else math.pi)
        tri = [(cx + tr * math.cos(a0 + j * 2 * math.pi / 3 - math.pi / 2), cy + tr * math.sin(a0 + j * 2 * math.pi / 3 - math.pi / 2)) for j in range(3)]
        d.polygon(tri, outline=lerp(c_alt, c_main, k / 4), width=S)
    bd = (3 + 4 * b) * S
    d.ellipse([cx - bd, cy - bd, cx + bd, cy + bd], fill=(255, 245, 220))
    # glow
    glow = img.filter(ImageFilter.GaussianBlur(6 * S))
    img = Image.blend(img, glow, 0.0)
    img = Image.fromarray(np.clip(np.asarray(img, np.int16) + (np.asarray(glow, np.int16) * (0.9 + 0.8 * b)).astype(np.int16), 0, 255).astype(np.uint8))
    if card: img = draw_card(img, *card)
    img = img.resize((W, H), Image.LANCZOS)
    return img

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--sutras"); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
    x, sr = load_audio(a.audio); B = bands(x, sr, a.fps); n = len(B)
    rows = []
    if a.sutras:
        rows = [l.rstrip("\n").split("\t") for l in open(a.sutras, encoding="utf-8") if l.strip() and not l.startswith("#")]
        rows = [r for r in rows if len(r) == 4]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-",
                            "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "baseline", "-level", "3.0",
                            "-pix_fmt", "yuv420p", "-b:v", "1200k", "-maxrate", "1400k", "-bufsize", "1400k", "-g", "60",
                            "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", a.out],
                           stdin=subprocess.PIPE)
    for i in range(n):
        t = i / a.fps; card = None
        if rows:
            k = int((t - 4) // CARD_CYC); ph = t - 4 - k * CARD_CYC  # first card 4 s in
            if t >= 4 and ph < CARD_LEN: card = (ph, rows[k % len(rows)])
        enc.stdin.write(frame(t, *B[i], card).tobytes())
        if i % (a.fps * 30) == 0: print(f"\r{t/60:5.1f} / {n/a.fps/60:.1f} min", end="", file=sys.stderr)
    enc.stdin.close(); enc.wait(); print(f"\nwrote {a.out}", file=sys.stderr)

if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Glitchy 80s boombox visualizer for the iPod nano 3G ("DJ hacker" family).

Usage: python3 boombox.py <input-audio> <output.m4v> [--title "RADIO NANO"] [--glitch 1.0]
Needs ffmpeg, numpy, pillow. Output: 320x240 H.264 Constrained Baseline 3.0 + AAC (nano 3G safe).

Layout: pixel HUD bar, a cassette window with reels that spin with the music, twin VU meters
with needles (L/R), a 16-band LED graphic EQ with peak caps, and an easter-egg ticker.
Glitch layer: beat-triggered slice tears, RGB split, scanlines and tape noise.
"""
import argparse, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 320, 240, 30
BG, PANEL, LINE = (8, 6, 16), (22, 18, 34), (70, 60, 100)
GRN, YEL, RED, CYN, MAG = (60, 255, 120), (255, 220, 60), (255, 50, 80), (0, 255, 210), (255, 47, 208)
EGGS = ["DON'T PANIC", "ANSWER = 42", "TOWEL: PACKED", "END OF LINE.", "GREETINGS, PROGRAM",
        "SHALL WE PLAY A GAME?", "DEFCON 5 // ALL CLEAR", "JACK IN: DECK ONLINE", "ICE DETECTED... BYPASSED",
        "MORE HUMAN THAN HUMAN", "NEON RAIN, LOW BATTERY", "88 MPH ON THE BPM", "THE GRID IS LISTENING"]

def font(sz):
    for f in ["DejaVuSansMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "/System/Library/Fonts/Menlo.ttc"]:
        try: return ImageFont.truetype(f, sz)
        except OSError: pass
    return ImageFont.load_default()

def analyse(path, sr=22050):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    st = np.frombuffer(raw, np.float32).reshape(-1, 2); mono = st.mean(1)
    hop, win = sr // FPS, 2048; n = len(mono) // hop
    edges = np.geomspace(40, 10000, 17); fr = np.fft.rfftfreq(win, 1 / sr); w = np.hanning(win)
    xs = np.pad(mono, (0, win)); sp = np.zeros((n, 16), np.float32); vu = np.zeros((n, 2), np.float32)
    for i in range(n):
        s = np.abs(np.fft.rfft(xs[i * hop:i * hop + win] * w))
        for j in range(16): sp[i, j] = s[(fr >= edges[j]) & (fr < edges[j + 1])].mean()
        seg = st[i * hop:(i + 1) * hop]; vu[i] = np.sqrt((seg ** 2).mean(0) + 1e-9)
    sp = np.log1p(sp * 4)
    for j in range(16):
        lo, hi = np.percentile(sp[:, j], 10), np.percentile(sp[:, j], 99); sp[:, j] = np.clip((sp[:, j] - lo) / max(hi - lo, 1e-6), 0, 1)
    vu = np.clip(20 * np.log10(vu + 1e-6) / 30 + 1.1, 0, 1)
    return sp, vu

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--title", default="RADIO NANO"); ap.add_argument("--glitch", type=float, default=1.0); a = ap.parse_args()
    sp, vu = analyse(a.audio); n = len(sp); rnd = random.Random(42)
    f8, f10, f12 = font(8), font(10), font(12)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "baseline", "-level", "3.0",
                            "-pix_fmt", "yuv420p", "-b:v", "1200k", "-maxrate", "1400k", "-bufsize", "1400k", "-g", "60",
                            "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    peaks = np.zeros(16); needle = np.zeros(2); reel = 0.0; sm = np.zeros(16)
    scan = np.ones((H, 1, 1), np.float32); scan[::3] = 0.62
    for i in range(n):
        t = i / FPS; s = sp[i]; sm = np.maximum(s, sm * 0.82); bass = sm[:3].mean()
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        # HUD bar
        d.rectangle([0, 0, W, 15], fill=PANEL)
        d.text((5, 2), f"{a.title} ▸ TAPE A", font=f10, fill=CYN)
        if int(t * 2) % 2 == 0: d.text((W - 48, 2), "● REC", font=f10, fill=RED)
        d.text((W - 118, 3), f"{int(t//60):02d}:{int(t%60):02d}", font=f8, fill=GRN)
        # cassette window with spinning reels
        d.rounded_rectangle([60, 22, 260, 84], 6, outline=LINE, fill=PANEL)
        d.rectangle([92, 38, 228, 70], fill=(30, 24, 44)); reel += 0.08 + 0.35 * bass
        for cx, rr in [(118, 13 + 3 * math.sin(t * 0.05)), (202, 16 - 3 * math.sin(t * 0.05))]:
            d.ellipse([cx - rr, 54 - rr, cx + rr, 54 + rr], fill=(60, 40, 30))
            d.ellipse([cx - 7, 47, cx + 7, 61], fill=(220, 220, 230))
            for k in range(6):
                ang = reel + k * math.pi / 3
                d.line([(cx, 54), (cx + 6 * math.cos(ang), 54 + 6 * math.sin(ang))], fill=BG, width=2)
        d.text((68, 25), "TYPE II  CrO2  90", font=f8, fill=MAG)
        # twin VU meters
        needle = needle * 0.7 + vu[i] * 0.3
        for k, x0 in enumerate([20, 170]):
            d.rounded_rectangle([x0, 92, x0 + 130, 148], 5, fill=(240, 226, 190))
            cx, cy = x0 + 65, 146
            for m in range(11):
                ang = math.pi * (1.15 + 0.7 * m / 10)
                col = RED if m >= 8 else (40, 30, 30)
                d.line([(cx + 44 * math.cos(ang), cy + 44 * math.sin(ang)), (cx + 50 * math.cos(ang), cy + 50 * math.sin(ang))], fill=col, width=1)
            ang = math.pi * (1.15 + 0.7 * needle[k])
            d.line([(cx, cy), (cx + 48 * math.cos(ang), cy + 48 * math.sin(ang))], fill=(20, 10, 10), width=2)
            d.text((x0 + 6, 95), "VU " + "LR"[k], font=f8, fill=(60, 50, 40))
        # 16-band LED graphic EQ with peak caps
        peaks = np.maximum(peaks - 0.025, sm); segs = 12; bw = 17; x0 = (W - 16 * (bw + 2)) // 2
        for j in range(16):
            lit = int(sm[j] * segs + 0.5); pk = min(segs - 1, int(peaks[j] * segs))
            for q in range(segs):
                y = 214 - q * 5; col = GRN if q < 7 else YEL if q < 10 else RED
                on = q < lit or q == pk
                d.rectangle([x0 + j * (bw + 2), y, x0 + j * (bw + 2) + bw, y + 3], fill=col if on else tuple(c // 7 for c in col))
        # easter-egg ticker
        egg = EGGS[int(t // 9) % len(EGGS)]; ph = (t % 9) / 9
        shown = egg[:int(min(1, ph * 3) * len(egg))] + ("_" if int(t * 3) % 2 else "")
        d.text((6, 224), "> " + shown, font=f10, fill=GRN)
        # glitch: beat tears, RGB split, scanlines, noise
        arr = np.asarray(img).astype(np.float32)
        g = a.glitch * max(0, bass - 0.55) * 2.2
        if g > 0.05:
            for _ in range(int(1 + g * 6)):
                y0 = rnd.randrange(0, H - 8); h_ = rnd.randrange(2, 12); sh = int(rnd.choice([-1, 1]) * g * rnd.randrange(4, 30))
                arr[y0:y0 + h_] = np.roll(arr[y0:y0 + h_], sh, axis=1)
            k_ = int(1 + 3 * g); arr[:, :, 0] = np.roll(arr[:, :, 0], -k_, 1); arr[:, :, 2] = np.roll(arr[:, :, 2], k_, 1)
        arr = arr * scan + np.random.normal(0, 6 * a.glitch, (H, W, 1))
        enc.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
        if i % (FPS * 30) == 0: print(f"\r{t/60:5.1f} / {n/FPS/60:.1f} min", end="", file=sys.stderr)
    enc.stdin.close(); enc.wait(); print(f"\nwrote {a.out}", file=sys.stderr)

if __name__ == "__main__": main()

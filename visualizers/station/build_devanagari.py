#!/usr/bin/env python3
"""Prepare Devanagari for the sutra cards. Only needed if you edit the lines.

Devanagari letters join and reorder, so drawing them one by one gives wrong text. This asks a
real shaping engine (HarfBuzz) to set each line once, then stores plain 1-bit pictures that the
renderer can use with nothing but numpy.

  brew install harfbuzz            # provides hb-view
  python3 station/build_devanagari.py sutras.tsv
"""
import os, shutil, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
FONT = os.path.join(HERE, "..", "fonts", "NotoSerifDevanagari-Light.ttf")
SIZE, WIDE, OVER = 30, 264, 4


def shape(s, size=SIZE):
    """One line as a boolean bitmap, cropped sideways and kept on a common baseline."""
    pgm = subprocess.run(["hb-view", "--font-file", FONT, "--font-size", str(size * OVER), "--margin", "0", "--output-format", "png",
                          "--script", "deva", "--language", "sa", "--variations", "wght=600", "--text", s], stdout=subprocess.PIPE, check=True).stdout
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1"], input=pgm, stdout=subprocess.PIPE, check=True).stdout
    w, h = np.frombuffer(pgm[16:24], ">u4"); a = 255 - np.frombuffer(p, np.uint8).reshape(h, w).astype(float)
    h2, w2 = h // OVER, w // OVER + 1; a = np.pad(a, ((0, 0), (0, w2 * OVER - w)))[:h2 * OVER]
    m = a.reshape(h2, OVER, w2, OVER).mean((1, 3)) > 96
    x = np.nonzero(m.any(0))[0]; return m[:, x[0]:x[-1] + 1]


def lines(s):
    """Fill lines up to WIDE. A single word too wide for the card is set smaller, never broken."""
    out = [""]
    for w in s.split():
        trial = (out[-1] + " " + w).strip()
        if out[-1] and shape(trial).shape[1] > WIDE: out.append(w)
        else: out[-1] = trial
    size = SIZE
    while max(shape(l, size).shape[1] for l in out) > WIDE: size -= 1
    return [shape(l, size) for l in out]


def stack(parts):
    w = max(p.shape[1] for p in parts); out = []
    for p in parts:
        y = np.nonzero(p.any(1))[0]; p = p[y[0]:y[-1] + 1]; l = (w - p.shape[1]) // 2
        out += [np.pad(p, ((0, 0), (l, w - p.shape[1] - l))), np.zeros((5, w), bool)]
    return np.vstack(out[:-1])


def main():
    from station.mandala import load_sutras
    if not shutil.which("hb-view"): sys.exit("This needs hb-view, which comes with HarfBuzz (brew install harfbuzz).")
    data, keys, ws = {}, [], []
    for num, dv, _, _ in load_sutras(sys.argv[1]):
        m = stack(lines(dv))
        data["b%d" % len(keys)] = np.packbits(m, axis=1); keys.append(dv); ws.append(m.shape[1]); print(num, m.shape[1], "x", m.shape[0])
    np.savez_compressed(os.path.join(HERE, "devanagari.npz"), keys=np.array(keys), w=np.array(ws), **data)


if __name__ == "__main__": main()

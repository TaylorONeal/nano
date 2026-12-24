"""Pixels: the palette, the typeface, the canvas and a tiny PNG writer. numpy + stdlib only.

Everything is drawn as palette indexes. Art lives on a 160x120 grid that is doubled to
320x240; type is drawn on the full 320x240 grid on top of it.
"""
import os, struct, unicodedata, zlib
import numpy as np

W, H = 320, 240          # the iPod's screen
AW, AH = 160, 120        # the art grid
HERE = os.path.dirname(os.path.abspath(__file__))

# NANO-16, the station palette.
NAMES = ["ink", "night", "slate", "fog", "paper", "amber", "tangerine", "tomato",
         "rose", "plum", "indigo", "sky", "teal", "mint", "moss", "sand"]
HEX = ["0E0B16", "1D1A2B", "3A3650", "7C7A93", "F2E9D0", "FFB627", "FF7A1A", "E5383B",
       "FF5C8A", "7B2D8B", "3D3BD9", "3FA7F5", "12B5A6", "8CE99A", "3E8E41", "B08968"]
PAL = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in HEX], np.uint8)
(INK, NIGHT, SLATE, FOG, PAPER, AMBER, TANGERINE, TOMATO,
 ROSE, PLUM, INDIGO, SKY, TEAL, MINT, MOSS, SAND) = range(16)
CLEAR = 255              # transparent, in sprites

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16


def bayer(h, w):
    """Ordered-dither thresholds, 0..1, tiled to h x w."""
    return np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def dither(level, colors):
    """Map level (0..1, any 2D array) onto a ramp of palette indexes with ordered dithering."""
    x = np.clip(level, 0, 1) * (len(colors) - 1)
    lo = np.minimum(x.astype(int), len(colors) - 2)
    return np.array(colors, np.uint8)[lo + ((x - lo) > bayer(*level.shape))]


def sprite(rows, key):
    """ASCII art to an index array. key maps a character to a palette index; others are clear."""
    w = max(len(r) for r in rows)
    return np.array([[key.get(c, CLEAR) for c in r.ljust(w)] for r in rows], np.uint8)


# ---- type -------------------------------------------------------------------
def _load_font():
    lines = [l.rstrip("\n") for l in open(os.path.join(HERE, "font.txt"), encoding="utf-8")]
    lines = [l for l in lines if l and not l.startswith("; ")]
    glyphs, i = {" ": np.zeros((9, 5), bool)}, 0
    while i < len(lines):
        chars = lines[i][2:].split(" ")
        rows = [l.split(" ") for l in lines[i + 1:i + 10]]
        for k, c in enumerate(chars):
            glyphs[c] = np.array([[p == "#" for p in r[k]] for r in rows])
        i += 10
    return glyphs


FONT = _load_font()
_ALIAS = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "…": "."}
TOP = 3                  # rows kept above the cap line for accents


def _glyph(cluster):
    """One 12x5 cell: 3 rows of accent room, 7 of letter, 2 of descender."""
    base, marks = cluster[0], cluster[1:]
    g = np.zeros((TOP + 9, 5), bool)
    g[TOP:] = FONT.get(_ALIAS.get(base, base), FONT["?"])
    ink = np.nonzero(g.any(1))[0]
    top = ink[0] if len(ink) else TOP
    for m in marks:
        if m == "\u0304":                              # macron: replaces the dot on i
            if base == "i": g[TOP] = False; top = TOP + 2
            g[top - 2, 1:4] = True
        elif m == "\u0323": g[TOP + 8, 2] = True       # dot below
        elif m == "\u0307": g[top - 2, 2] = True       # dot above
        elif m == "\u0301": g[top - 2, 3] = g[max(0, top - 3), 4] = True   # acute
        elif m == "\u0303": g[top - 2, [1, 3]] = g[max(0, top - 3), 2] = True   # tilde
    return g


def _clusters(s):
    out = []
    for ch in unicodedata.normalize("NFD", s):
        if out and unicodedata.combining(ch): out[-1] += ch
        else: out.append(ch)
    return out


_CACHE = {}


def text_mask(s, sx=1, sy=1, bold=False):
    """Boolean bitmap of a line of text. Row TOP*sy is the cap line."""
    k = (s, sx, sy, bold)
    if k not in _CACHE:
        cs = _clusters(s) or [" "]
        adv = 7 if bold else 6
        m = np.zeros((TOP + 9, adv * len(cs)), bool)
        for i, c in enumerate(cs): m[:, adv * i:adv * i + 5] = _glyph(c)
        if bold: m[:, 1:] |= m[:, :-1].copy()
        if len(_CACHE) > 4000: _CACHE.clear()
        _CACHE[k] = m.repeat(sy, 0).repeat(sx, 1)
    return _CACHE[k]


def text_w(s, sx=1, bold=False): return (7 if bold else 6) * len(_clusters(s)) * sx - sx


def wrap(s, cols):
    lines = [""]
    for w in s.split():
        t = (lines[-1] + " " + w).strip()
        if len(_clusters(t)) <= cols or not lines[-1]: lines[-1] = t
        else: lines.append(w)
    return lines


# ---- canvas -----------------------------------------------------------------
class Canvas:
    """art: 120x160 pixel art. After flip(), px: 240x320, where type goes."""
    def __init__(self, bg=INK):
        self.art = np.full((AH, AW), bg, np.uint8); self.px = None

    def rect(self, x, y, w, h, c):
        self.art[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = c

    def blit(self, s, x, y):
        h, w = s.shape
        x0, y0, x1, y1 = max(0, x), max(0, y), min(AW, x + w), min(AH, y + h)
        if x1 <= x0 or y1 <= y0: return
        p = s[y0 - y:y1 - y, x0 - x:x1 - x]; d = self.art[y0:y1, x0:x1]
        np.copyto(d, p, where=p != CLEAR)

    def flip(self):
        self.px = self.art.repeat(2, 0).repeat(2, 1); return self

    def box(self, x, y, w, h, c):
        self.px[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = c

    def mask(self, m, x, y, c):
        h, w = m.shape
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0: return
        self.px[y0:y1, x0:x1][m[y0 - y:y1 - y, x0 - x:x1 - x]] = c

    def text(self, s, x, y, c, sx=1, sy=None, bold=False, shadow=None, align="l"):
        """y is the cap line. align l, c or r about x."""
        sy = sy or sx; m = text_mask(s, sx, sy, bold); w = text_w(s, sx, bold)
        x = x - w // 2 if align == "c" else x - w if align == "r" else x
        y -= TOP * sy
        if shadow is not None: self.mask(m, x + sx, y + sy, shadow)
        self.mask(m, x, y, c)


def rgb(px): return PAL[px]


def write_png(path, img, scale=1):
    """img: 2D palette indexes, or HxWx3. Written with zlib, no Pillow."""
    img = img.repeat(scale, 0).repeat(scale, 1); h, w = img.shape[:2]
    raw = np.zeros((h, 1 + w * (img.ndim == 3 and 3 or 1)), np.uint8); raw[:, 1:] = img.reshape(h, -1)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2 if img.ndim == 3 else 3, 0, 0, 0))
    if img.ndim == 2: out += chunk(b"PLTE", PAL.tobytes())
    open(path, "wb").write(out + chunk(b"IDAT", zlib.compress(raw.tobytes(), 9)) + chunk(b"IEND", b""))

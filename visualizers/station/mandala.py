"""CH04 MANDALA. Eight-fold symmetry by construction: one 45 degree wedge is computed and the
rest is that wedge, folded. Colour moves outward one ring at a time, a bar per wave. No flashes."""
import os
import numpy as np
from . import engine as E, gfx as G

CYCLE, SHOW, LEAD = 30.0, 17.0, 4.0
RAMPS = ([G.PLUM, G.ROSE, G.TANGERINE, G.AMBER], [G.INDIGO, G.SKY, G.TEAL, G.MINT], [G.PLUM, G.INDIGO, G.SKY, G.PAPER], [G.TOMATO, G.TANGERINE, G.AMBER, G.SAND])
#        inner outer petals kind
RINGS = ((0, 7, 8, "disc"), (7, 20, 8, "petal"), (20, 27, 16, "bead"), (27, 44, 16, "petal"), (44, 49, 32, "dash"),
         (49, 79, 8, "lotus"), (79, 86, 32, "bead"), (86, 106, 16, "petal"))


def load_sutras(path):
    """Verse cards: number, Devanagari, transliteration, English, tab separated.
    The older "1.2 transliteration (middle dot) English" one-liners work too, without the script."""
    rows = []
    for l in open(path, encoding="utf-8"):
        l = l.rstrip("\n")
        if not l.strip() or l.startswith("#"): continue
        r = l.split("\t")
        if len(r) == 1 and "\u00b7" in l:
            left, en = l.split("\u00b7", 1); num, _, ia = left.strip().partition(" "); r = [num, "", ia.strip(), en.strip()]
        if len(r) == 4: rows.append(r)
    return rows


def devanagari():
    """Pre-shaped line bitmaps, keyed by text. See build_devanagari.py."""
    z = np.load(os.path.join(G.HERE, "devanagari.npz")); out = {}
    for k, key in enumerate(z["keys"]): out[str(key)] = np.unpackbits(z["b%d" % k], axis=1)[:, :int(z["w"][k])].astype(bool)
    return out


class Channel:
    ch, name = "CH04", "MANDALA"

    def __init__(self, t, sutras=None):
        self.t = t; self.cards = []
        y, x = np.mgrid[:120, :160]; a, b = np.abs(x - 79.5), np.abs(y - 59.5)
        hi, lo = np.maximum(a, b), np.minimum(a, b); self.r = np.hypot(hi, lo); self.th = np.arctan2(lo, hi)
        if sutras:
            deva = devanagari(); miss = 0
            for num, dv, ia, en in sutras:
                self.cards.append((num, deva.get(dv), ia, en)); miss += bool(dv) and dv not in deva
            if miss: print("  note: %d sutra line(s) have no prepared Devanagari and will show without it (see build_devanagari.py)" % miss)

    def art(self, i):
        t = self.t; out = np.full((120, 160), G.INK, np.uint8); barpos = t.bar[i] + (t.inbar[i] + t.phase[i]) / 4
        puff = int(round(4 * t.slow[i])); ramp = RAMPS[int(t.section[i]) % 4]; old = RAMPS[int(t.section[i] - 1) % 4]
        r = self.r - puff * np.clip(self.r / 40, 0, 1); since = t.time[i] - t.cues[int(t.section[i])]
        for k, (r0, r1, n, kind) in enumerate(RINGS):
            use = ramp if since > k * .12 or t.section[i] == 0 else old
            step = int(np.floor(barpos - k / len(RINGS))); u = (r - r0) / (r1 - r0); inside = (u >= 0) & (u < 1)
            c1, c2, c3 = use[(k - step) % 4], use[(k - step + 1) % 4], use[(k - step + 2) % 4]
            v = np.abs(((self.th * n / (2 * np.pi) + (.5 if k == 3 else 0)) % 1) - .5) * 2       # 0 on a petal's axis, 1 between
            if kind == "disc": z = np.where(r < 2.2 + 1.5 * t.bass[i], G.PAPER, np.where(r < 5, c1, G.INK))
            elif kind == "bead":
                w = 2 * np.pi * (r0 + r1) / 2 / n; d = np.hypot(v * w / 2, r - (r0 + r1) / 2); on = 1.1 + 1.3 * t.high[i]
                z = np.where(d < on, c3, G.INK)
            elif kind == "dash": z = np.where((v < .55) & (np.abs(u - .5) < .3), c1, G.INK)
            elif kind == "lotus":                            # broad pointed petals, a second row showing between them
                z = np.full(u.shape, G.NIGHT, np.uint8); up = np.clip(u, 0, 1)
                for w, tone in ((1 - v, (c3, G.INK, G.NIGHT, c3)), (v, (c1, G.INK, c2, c1, G.INK, c3))):
                    q = w / np.maximum(1e-6, 1.02 * (1 - up ** 2.2) ** .7)
                    if w is not v: q = w / np.maximum(1e-6, .9 * (1 - (up * 1.05).clip(0, 1) ** 4) ** .7)
                    for e, col in zip((1, .84, .74, .5, .34, .24), tone): z = np.where(q < e, col, z)
            else:
                edge = np.sin(np.pi * np.clip(u, 0, 1) ** (.75 if kind == "petal" else .62)) ** .8
                z = np.where(v < edge * .92, c1, G.NIGHT); z = np.where(v < edge * .62, G.INK, z); z = np.where(v < edge * .46, c2, z)
                z = np.where((v < edge * .16) & (u > .2) & (u < .8), c3, z)
            out[inside] = z[inside]
        return out

    def frame(self, i):
        t = self.t; c = G.Canvas(); c.art = self.art(i); s = t.time[i]; card = None
        if self.cards and s >= LEAD:
            k, ph = divmod(s - LEAD, CYCLE)
            if ph < SHOW: card = self.cards[int(k) % len(self.cards)]
        if card:                                             # the frame opens and closes in whole steps
            o = min(1, int(ph * 15) / 7, int((SHOW - ph) * 15) / 7); w, h = int(70 * o) + 2, int(46 * o) + 2
            c.rect(80 - w - 2, 60 - h, 2 * w + 4, 2 * h, G.INK); c.rect(80 - w, 60 - h - 2, 2 * w, 2 * h + 4, G.INK)
            c.rect(80 - w - 1, 60 - h + 1, 2 * w + 2, 2 * h - 2, G.SAND); c.rect(80 - w + 1, 60 - h - 1, 2 * w - 2, 2 * h + 2, G.SAND)
            c.rect(80 - w, 60 - h, 2 * w, 2 * h, G.NIGHT)
        E.chrome_art(c, t, i, fill=G.SAND); c.flip()
        if card and o == 1: self._card(c, ph, *card)
        E.chrome_text(c, t, i, self.ch, self.name, plate=G.SAND)
        return c.px

    def _card(self, c, ph, num, deva, ia, en):
        c.text("YOGA SUTRA " + num, 160, 39, G.SAND, bold=True, align="c"); cols = 21
        ial = G.wrap(ia, 42) if len(G._clusters(ia)) <= 84 else G.wrap(ia, 44)
        enl = G.wrap(en, cols); dh = deva.shape[0] if deva is not None else 0
        tall = 10 * bool(dh) + dh + 20 * len(ial) + 4 + 18 * len(enl); at = 4.2
        if tall > 154:                                       # too long for one card: script first, then the English
            if ph < 8.5: enl, ial = [], ial if dh + 14 + 20 * len(ial) <= 150 else []
            else: deva, dh, at = None, 0, 8.7
            tall = 10 * bool(dh) + dh + 20 * len(ial) + 4 + 18 * len(enl)
        y = 52 + max(0, (154 - tall) // 2)
        if deva is not None:                                 # wiped in from the left, in steps
            m = deva.copy(); m[:, int(8 * max(0, int((ph - .6) * 15) * 2.6)):] = False
            c.mask(m, 160 - m.shape[1] // 2, y, G.AMBER); y += dh + 10
        if ph > 3:
            for k, l in enumerate(ial): c.text(l, 160, y + 20 * k, G.PAPER, 1, 2, align="c")
        y += 20 * len(ial) + 4; left = max(0, int((ph - at) * 15))          # typed on, two frames a letter
        for l in enl:
            x = 160 - G.text_w(l, 2) // 2; c.text(l[:left], x, y, G.MINT, 2)
            if 0 < left < len(l): c.box(x + 12 * left, y, 10, 14, G.MINT)
            left = max(0, left - len(l)); y += 18

"""CH01 DECK. The whole track on one strip, the next few seconds on another, and a platter
at exactly 33 1/3. The waveform moves one art pixel per frame, so it never shimmers."""
import numpy as np
from . import engine as E, gfx as G

HEAD = 48                                   # playhead column; everything right of it hasn't happened yet
WY, WH = 28, 34                             # scrolling wave: top, height
OY, OH = 20, 32                             # overview strip, in screen pixels
CX, CY, R = 26, 90, 23                      # platter


def _wave(cols, h, played=False):
    """3-band envelope to a mirrored picture: bass outside, highs at the core."""
    n = len(cols); mid = h // 2; out = np.full((h, n), G.NIGHT, np.uint8); y = np.abs(np.arange(h) - (h - 1) / 2)[:, None]
    for k, (c, g) in enumerate(((G.TOMATO, 1.0), (G.AMBER, .66), (G.PAPER, .36))):
        out[np.broadcast_to(y < cols[None, :, k] ** 1.3 * mid * g, out.shape)] = c
    return out


class Channel:
    ch, name = "CH01", "DECK"

    def __init__(self, t):
        self.t = t; pad = 160
        # the scrolling strip, drawn once for the whole track
        w = _wave(E.overview(t, t.n), WH); s = np.full((WH, t.n + 2 * pad), G.NIGHT, np.uint8)
        grid = np.full((WH, t.n + 2 * pad), G.CLEAR, np.uint8)
        for k, b in enumerate(t.beats):
            x = int(round(b * E.FPS)) + pad
            if not 0 <= x < s.shape[1]: continue
            one = (k - t.down) % 4 == 0; s[:, x] = G.SLATE
            grid[:(5 if one else 2), x] = grid[-(5 if one else 2):, x] = G.PAPER if one else G.FOG
        a = s[:, pad:pad + t.n]; np.copyto(a, w, where=w != G.NIGHT)
        np.copyto(s, grid, where=grid != G.CLEAR)
        for j, c in enumerate(t.cues):
            x = int(round(c * E.FPS)) + pad; s[:, x] = G.MINT
            tag = G.text_mask(chr(65 + j))[G.TOP:G.TOP + 7, :5]; s[0:9, x:x + 8] = G.MINT; s[1:8, x + 2:x + 7][tag] = G.INK
        self.strip, self.pad = s, pad
        ov = E.overview(t, 304); self.over = _wave(ov, OH); self.dim = np.where(self.over == G.NIGHT, G.NIGHT, G.SLATE).astype(np.uint8)
        # platter geometry
        y, x = np.mgrid[-R:R + 1, -R:R + 1]; self.r = np.hypot(x, y); self.a = np.arctan2(y, x)
        base = np.full(self.r.shape, G.CLEAR, np.uint8); base[self.r <= R + .3] = G.INK
        base[(self.r <= R - 3) & (self.r.astype(int) % 3 == 0)] = G.NIGHT
        sheen = (np.abs(np.sin(self.a + .8)) < .30) & (self.r < R - 3) & (self.r > 9); base[sheen & (self.r.astype(int) % 3 != 0)] = G.SLATE
        base[(self.r > R - 3) & (self.r <= R + .3)] = G.FOG
        self.base = base

    def _platter(self, c, i):
        turn = 2 * np.pi * (i / E.FPS) * (100 / 3 / 60); p = self.base.copy()
        for q in turn + np.arange(20) * np.pi / 10:                       # strobe dots on the rim
            p[int(round(R + (R - 1.2) * np.sin(q))), int(round(R + (R - 1.2) * np.cos(q)))] = G.INK
        lab = self.r <= 8.4; p[lab] = G.AMBER; p[lab & (self.r > 7.3)] = G.TANGERINE
        q = (self.a - turn + np.pi) % (2 * np.pi) - np.pi
        p[(np.abs(q) < .55) & (self.r > 2.6) & (self.r < 7.4)] = G.TOMATO
        p[(np.abs(q) > 2.5) & (self.r > 3.6) & (self.r < 6)] = G.PAPER
        p[self.r < 1.5] = G.INK
        c.blit(p, CX - R, CY - R)
        # the arm walks inward as the track plays, which is what arms do
        px, py = CX + 29, CY - 21; k = i / self.t.n; rad = 20 - 9 * k; ang = -.12 + .5 * k
        ex, ey = CX + rad * np.cos(ang), CY + rad * np.sin(ang)
        for u in np.linspace(0, 1, 60):
            c.rect(int(px + (ex - px) * u), int(py + (ey - py) * u), 2 if u < .9 else 3, 2 if u < .9 else 3, G.PAPER if u < .86 else G.TOMATO)
        c.rect(px - 2, py - 2, 6, 6, G.FOG); c.rect(px - 1, py - 1, 4, 4, G.PAPER)

    def frame(self, i):
        t = self.t; c = G.Canvas(G.INK)
        c.art[WY:WY + WH] = self.strip[:, i + self.pad - HEAD:i + self.pad - HEAD + 160]
        past = c.art[WY:WY + WH, :HEAD]; past[(past == G.PAPER) | (past == G.AMBER)] = G.FOG; past[past == G.TOMATO] = G.PLUM
        c.rect(HEAD, WY - 2, 1, WH + 4, G.PAPER); c.rect(HEAD - 1, WY - 2, 3, 2, G.PAPER); c.rect(HEAD - 1, WY + WH, 3, 2, G.PAPER)
        self._platter(c, i)
        # four beats to the bar
        for b in range(4):
            on = b == t.inbar[i]; c.rect(60 + 12 * b, 107, 10, 5, (G.TOMATO if b == 0 else G.AMBER) if on else G.NIGHT)
        # meter
        x0 = 112
        for b in range(16):
            v = int(round(t.bands[i, b] * 14)); cap = int(round(t.caps[i, b] * 14)); x = x0 + 3 * b - (b > 99)
            for s in range(14):
                c.rect(x, 110 - 3 * s, 2, 2, (G.TOMATO if s > 11 else G.AMBER if s > 8 else G.MINT) if s < v else G.NIGHT)
            if cap: c.rect(x, 110 - 3 * (cap - 1), 2, 2, G.PAPER)
        E.chrome_art(c, t, i); c.flip()
        # whole track, drawn at full resolution
        x = int(304 * i / t.n); c.px[OY:OY + OH, 8:312] = self.over; c.px[OY:OY + OH, 8:8 + x] = self.dim[:, :x]
        c.box(8 + x, OY - 2, 2, OH + 4, G.PAPER)
        for s in t.cues[1:]: c.box(8 + int(304 * s / t.dur), OY - 2, 2, 4, G.MINT); c.box(8 + int(304 * s / t.dur), OY + OH - 2, 2, 4, G.MINT)
        bpm = "%.0f" % t.localbpm[i] if t.sure else "--"
        c.text(bpm, 120, 146, G.PAPER, 5 if len(bpm) < 3 else 5, 6)
        c.text("BPM", 120, 196, G.AMBER, 1, 2, bold=True)
        c.text("BAR %d" % (t.bar[i] + 1), 214, 196, G.FOG, 1, 2, bold=True, align="r")
        recent = t.cues[(t.time[i] - t.cues >= 0) & (t.time[i] - t.cues < .07) & (t.cues > 0)]
        E.chrome_text(c, t, i, self.ch, self.name, plate=G.MINT if len(recent) else G.AMBER)
        return c.px

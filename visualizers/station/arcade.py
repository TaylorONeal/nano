"""CH03 ARCADE. Attract mode for a game that was laid out by the song. Jumps leave on a beat and
land on a beat, coins sit exactly where the hats are, the ground follows the bass. A live
visualizer couldn't do this: the level has to be built before the first note plays."""
import numpy as np
from . import engine as E, gfx as G

PX, SPEED, BASE, STEP, HOP = 40, 2, 104, 5, 24
K = {"k": G.INK, "r": G.TOMATO, "p": G.PAPER, "a": G.AMBER, "f": G.FOG, "t": G.TANGERINE, "s": G.SAND, "n": G.NIGHT, "m": G.MINT, "l": G.SLATE, "o": G.ROSE}
BODY = ["..........p..", ".........f...", "........f....", ".kkkkkkkkkkk.", "krrrrrrrrrrrk", "krpppppppppak", "krpkppppkppak", "krpkppppkpprk",
        "krppppppppprk", "krrrrrrrrrrrk", "krararararrrk", ".kkkkkkkkkkk."]
LEGS = [["..kk...kk....", ".kk.....kk...", ".pp......pp.."], ["...kk.kk.....", "...kk.kk.....", "...pp.ppp...."],
        ["....kkk......", "...kk.kk.....", "..pp..pp....."], ["...kk.kk.....", "...kk.kk.....", "...ppppp....."]]
AIR = ["..kk....kk...", "..pp....kk...", ".........pp.."]
PIP = [G.sprite(BODY + l, K) for l in LEGS]; PIP_AIR = G.sprite(BODY + AIR, K)
CRATE = G.sprite(["kkkkkkkkk", "ksssssssk", "kssskpssk", "ksskpsssk", "kskpssssk", "ksssssssk", "kkkkkkkkk"], K)
SPEAKER = G.sprite(["kkkkkkkkk", "klllllllk", "kllkkkllk", "kllkokllk", "kllkkkllk", "klkkkkklk", "klkookklk", "klkookklk", "klkkkkklk", "klllllllk", "kkkkkkkkk"], K)
COIN = [G.sprite(x, K) for x in (["..aa..", ".aapa.", ".apaa.", ".apaa.", ".aapa.", "..tt.."], ["..aa..", "..ap..", "..ap..", "..ap..", "..ap..", "..tt.."],
                                 ["..aa..", "..aa..", "..aa..", "..aa..", "..aa..", "..tt.."], ["..aa..", "..pa..", "..pa..", "..pa..", "..pa..", "..tt.."])]
FLAG = G.sprite(["p........", "pmmmmmmm.", "pmmmmmmmm", "pmmmmmmmm", "pmmmmmmm.", "pmmmmm...", "p........"] + ["p........"] * 13, K)


class Channel:
    ch, name = "CH03", "ARCADE"

    def __init__(self, t):
        self.t = t; n = t.n; per = 60 / t.bpm; hop = max(1, int(np.ceil(.45 / per)))
        bar_t = lambda b: t.beats[min(len(t.beats) - 1, max(0, t.down + 4 * b))]
        lv = np.round(t.barbass * 3).astype(int)
        for b in range(1, len(lv)): lv[b] = np.clip(lv[b], lv[b - 1] - 2, lv[b - 1] + 2)
        self.lv = lv
        # ---- jumps: (start, end, from level, to level)
        J = []; self.things = []; loud = t.barloud > max(.86, np.percentile(t.barloud, 70))
        for b in range(len(lv)):
            k = t.down + 4 * b; nxt = lv[min(b + 1, len(lv) - 1)]
            if t.barloud[b] > .12 and b and hop <= 2:
                J.append((t.beats[k + 1], t.beats[k + 1 + hop], lv[b], lv[b]))
                self.things.append(((J[-1][0] + J[-1][1]) / 2, SPEAKER if loud[b] else CRATE, lv[b]))
            if (nxt != lv[b] or (loud[b] and b % 2)) and k + 4 < len(t.beats) and b + 1 < len(lv) and hop <= 2:
                J.append((t.beats[k + 4 - hop], t.beats[k + 4], lv[b], nxt))
        J = [j for j in J if j[1] < t.dur - .1]; self.J = J; self.things = [q for q in self.things if q[0] < t.dur - .4]
        # ---- ground height along the world, one entry per art pixel
        L = SPEED * n + 400; g = np.full(L, lv[0]); wx = lambda s: int(round(s * E.FPS * SPEED)) + PX
        for b in range(1, len(lv)):
            d = lv[b] - lv[b - 1]; g[max(0, wx(bar_t(b)) + (-7 if d < 0 else 0)):] = lv[b]
        self.g = BASE - STEP * g
        # ---- Pip's feet, every frame
        ft = t.time; bars = np.clip(t.bar, 0, len(lv) - 1); self.feet = BASE - STEP * lv[bars].astype(float); self.air = np.zeros(n, bool)
        for a, e, l0, l1 in J:
            m = (ft > a) & (ft < e); u = (ft[m] - a) / (e - a)
            self.feet[m] = BASE - STEP * (l0 + (l1 - l0) * u) - HOP * (1 - np.abs(2 * u - 1) ** 2.4); self.air |= m
        self.feet = np.round(self.feet).astype(int); self.wx = wx
        # ---- coins on the path, at the hats
        self.coins = []; last = -9
        for s in t.onsets[2]:
            f = int(round(s * E.FPS))
            if f < n and f - last >= 5 and f > 8: self.coins.append((f, self.feet[f] - 8)); last = f
        self.cf = np.array([c[0] for c in self.coins], int); self.kf = np.round(t.cues[1:] * E.FPS).astype(int)
        self.end = n - int(min(3.6, t.dur * .15) * E.FPS)
        self._sky()

    def _sky(self):
        y = np.linspace(0, 1, 120)[:, None].repeat(160, 1)
        s = G.dither(y ** .85 * 1.06, [G.INK, G.NIGHT, G.INDIGO, G.PLUM, G.ROSE, G.TANGERINE, G.AMBER])
        rng = np.random.RandomState(7)
        for _ in range(26): s[rng.randint(10, 40), rng.randint(0, 160)] = G.PAPER if rng.rand() < .4 else G.FOG
        yy, xx = np.mgrid[:120, :160]; d = np.hypot(xx - 112, yy - 66); sun = d < 23
        cut = np.isin(yy, [66, 71, 72, 76, 77, 78, 81, 82, 83, 84]); s[sun & ~cut] = np.where(yy < 58, G.PAPER, G.AMBER)[sun & ~cut]
        self.sky = s
        x = np.arange(480); h = 12 + 6 * np.sin(x * 2 * np.pi / 160) + 4 * np.sin(x * 2 * np.pi / 96 + 1) + 2 * np.sin(x * 2 * np.pi / 40)
        self.hill = h.astype(int); h2 = 6 + 4 * np.sin(x * 2 * np.pi / 120 + 2) + 3 * np.sin(x * 2 * np.pi / 60); self.hill2 = h2.astype(int)
        m = np.full((52, 17), G.CLEAR, np.uint8)               # a radio mast
        for q in range(4, 52):
            w = 1 + (q - 4) * 7 // 48; m[q, [8 - w, 8 + w]] = G.NIGHT
            k = (q * 3) % (2 * w + 1); m[q, 8 - w + k] = m[q, 8 + w - k] = G.NIGHT
        m[0:6, 8] = G.NIGHT; m[14, 4:13] = G.NIGHT; self.mast = m

    def score(self, i): return 10 * int((self.cf <= i).sum()) + 100 * int((self.kf <= i).sum())

    def world(self, i, pip=True):
        """The art layer. Returns (canvas, Pip's sprite, x, y)."""
        t = self.t; c = G.Canvas(); c.art[:] = self.sky; x = np.arange(160); yy = np.arange(120)[:, None]
        far = 104 - self.hill[(x + i // 8) % 480]; c.art[yy >= far] = G.PLUM
        for k in range(3):
            mx = (30 + 110 * k - i // 4) % 330 - 20; c.blit(self.mast, mx, 46)
            if t.phase[i] < .35: c.rect(mx + 7, 45, 3, 2, G.TOMATO)
        near = 106 - self.hill2[(x + i // 3) % 480]; c.art[yy >= near] = G.INDIGO
        cam = SPEED * i; g = self.g[cam:cam + 160]; wxs = cam + x
        c.art[yy >= g] = G.NIGHT; brick = ((yy - g) % 6 == 5) | ((wxs + 6 * (((yy - g) // 6) % 2)) % 12 == 0); c.art[(yy >= g + 3) & brick] = G.SLATE
        c.art[(yy >= g) & (yy < g + 3)] = G.MOSS; c.art[yy == g] = G.MINT; c.art[(yy == g + 2) & (wxs % 4 < 2)] = G.NIGHT
        for s in t.cues[1:]:
            fx = self.wx(s) - cam
            if -12 < fx < 160: c.blit(FLAG, fx, int(self.g[self.wx(s) + 1]) - 20)
        self.boxes = []
        for s, spr, l in self.things:
            q = self.wx(s) - cam - spr.shape[1] // 2
            if -12 < q < 165: y = BASE - STEP * l - spr.shape[0]; c.blit(spr, q, y); self.boxes.append((spr, q, y))
        for f, y in self.coins:
            q = SPEED * (f - i) + PX
            if q > 164: break
            if f > i: c.blit(COIN[(i // 4) % 4], q - 3, int(y) - 3)
            elif i - f < 6:
                for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): z = 4 + i - f; c.rect(PX + a * z, int(y) - 4 + b * z, 1, 1, G.PAPER)
        spr = PIP_AIR if self.air[i] else PIP[int(t.phase[i] * 8) % 4] if t.sure else PIP[(i // 4) % 4]
        x0, y0 = PX - 6, int(self.feet[i]) - spr.shape[0]
        if pip: c.blit(spr, x0, y0)
        return c, spr, x0, y0

    def frame(self, i):
        t = self.t; c, *_ = self.world(i); done = i >= self.end
        if done: c.rect(22, 30, 116, 60, G.INK); c.rect(24, 32, 112, 56, G.NIGHT); c.rect(24, 32, 112, 2, G.MINT)
        E.chrome_art(c, t, i, fill=G.ROSE); c.flip(); sec = int(t.section[i])
        if done:
            c.text("STAGE CLEAR", 160, 78, G.MINT, 2, 3, align="c")
            c.text("COINS %5d" % (self.cf <= i).sum(), 160, 114, G.PAPER, 2, align="c"); c.text("SCORE %05d" % self.score(i), 160, 134, G.AMBER, 2, align="c")
            c.text("INSERT NEXT SONG", 160, 160, G.FOG if (i // 15) % 2 else G.NIGHT, align="c", bold=True)
        else:
            c.text("%05d" % self.score(i), 8, 25, G.PAPER, 2, shadow=G.INK); c.text("STAGE " + chr(65 + sec), 312, 25, G.AMBER, 2, shadow=G.INK, align="r")
            if (i // 20) % 2: c.text("DEMO PLAY", 160, 44, G.PAPER, 1, 2, bold=True, shadow=G.INK, align="c")
        E.chrome_text(c, t, i, self.ch, self.name, plate=G.ROSE)
        return c.px

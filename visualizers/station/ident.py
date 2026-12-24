"""The station ident: five seconds of colour bars, a callsign and three notes."""
import numpy as np
from . import engine as E, gfx as G

BARS = (G.PAPER, G.AMBER, G.SKY, G.MINT, G.ROSE, G.TOMATO, G.INDIGO, G.NIGHT)


def chime(dur=5.0, sr=44100):
    n = int(dur * sr); t = np.arange(n) / sr; out = np.zeros(n)
    for k, m in enumerate((76, 72, 79, 84)):
        u = np.maximum(0, t - .5 - .5 * k); f = 440 * 2 ** ((m - 69) / 12)
        out += (t >= .5 + .5 * k) * (np.sign(np.sin(2 * np.pi * f * u)) * .25 + np.sin(2 * np.pi * f * u) * .75) * np.exp(-u * 3.2) * np.minimum(1, u / .004)
    return (.45 * out / np.abs(out).max() * np.minimum(1, (dur - t) / .2)).astype(np.float32)


class Channel:
    ch, name = "NANO", "IDENT"

    def __init__(self, t): self.t = t

    def frame(self, i):
        t = self.t; s = t.time[i]; c = G.Canvas(G.INK)
        shown = min(8, int(s * 10) + 1)
        for k in range(shown): c.rect(20 * k, 0, 20, 62, BARS[k])
        for k in range(shown): c.rect(20 * k, 62, 20, 5, BARS[7 - k])
        c.rect(0, 67, 160, 53, G.INK); c.rect(0, 118, int(160 * (i + 1) / t.n), 2, G.AMBER)
        if s > .5: c.rect(16, 20, 128, 28, G.INK)
        c.flip()
        if s > .5: c.text("RADIO NANO"[:int((s - .5) * 15) + 1], 42, 51, G.PAPER, 4, 5)
        rows = (("1 DECK", 42, G.AMBER), ("2 TRACKER", 166, G.MINT), ("3 ARCADE", 42, G.ROSE), ("4 MANDALA", 166, G.SAND))
        for k, (l, x, col) in enumerate(rows):
            if s > 1 + .5 * k: c.text(l, x, 146 + 22 * (k // 2), col, 2)
        if s > 3: c.text("BROADCASTING TO ONE (1) IPOD", 160, 202, G.PAPER, 1, 2, bold=True, align="c")
        return c.px

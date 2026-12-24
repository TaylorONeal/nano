"""CH02 TRACKER. A pattern editor running in reverse: instead of playing what is written, it
writes down what it heard. Kick, snare and hat cells only appear where a hit was detected."""
import numpy as np
from . import engine as E, gfx as G

COLS = (("KICK", G.TOMATO, "C-2"), ("SNARE", G.AMBER, "D-2"), ("HAT", G.SKY, "F#2"), ("LEAD", G.ROSE, None))
X = (38, 110, 182, 254); ROW = 16; TOPY = 62; NOW = 4; SHOWN = 8
COPPER = (G.PLUM, G.ROSE, G.TANGERINE, G.AMBER, G.TANGERINE, G.ROSE, G.PLUM)


class Channel:
    ch, name = "CH02", "TRACKER"

    def __init__(self, t):
        self.t = t; self.first = t.down * 4
        self.msg = "  *  ".join(["RADIO NANO", "NOW PLAYING: " + t.title.upper(), "NOBODY WROTE THIS PATTERN. THE STATION LISTENED TO THE WHOLE TRACK AND WROTE DOWN THE HITS",
                                 "%s, %d BARS, %d SECTIONS" % ("%.0f BPM" % t.bpm if t.sure else "NO STEADY BEAT", t.nbars, len(t.cues)),
                                 "GREETINGS TO EVERY CLICK WHEEL STILL CLICKING", ""])
        self.glyph = [None if ch == " " else G.text_mask(ch, 2, 2) for ch in self.msg]
        cue_rows = {int(np.argmin(np.abs(t.rows - s))): j for j, s in enumerate(t.cues)}; self.cue_rows = cue_rows

    def _scopes(self, c, i):
        t = self.t; r = t.row[i]
        for k, (nm, col, _) in enumerate(COLS):
            x = X[k] // 2; c.rect(x - 1, 9, 32, 14, G.NIGHT)
            since = t.time[i] - t.rows[r]
            if k < 3:                                  # a decaying ring from the last hit
                past = t.onsets[k][t.onsets[k] <= t.time[i] + .001]
                age = t.time[i] - past[-1] if len(past) else 9; amp = 6 * np.exp(-age * 7); f = (.35, .9, 2.1)[k]
            else: amp = 6 * t.lead[r, 1] * np.exp(-since * 3) * (t.lead[r, 0] > 0); f = .3 + (t.lead[r, 0] - 45) / 60
            u = np.arange(30); y = np.round(np.sin(u * f + (i // 2) * .9) * amp * np.hanning(32)[1:31]).astype(int)
            for a in range(30):
                lo, hi = sorted((y[a], y[max(0, a - 1)])); c.rect(x + a, 16 + lo, 1, hi - lo + 1, col)

    def frame(self, i):
        t = self.t; c = G.Canvas(G.INK); r = int(t.row[i]); self._scopes(c, i)
        y0 = TOPY // 2; c.rect(0, y0 + NOW * 8 - 1, 160, 9, G.MINT)
        for q in range(SHOWN + 1):                     # beat rows get a quiet stripe
            rr = r + q - NOW
            if q != NOW and (rr - self.first) % 4 == 0 and 0 <= rr < len(t.rows): c.rect(0, y0 + q * 8 - 1 + (1 if q > NOW else -1), 160, 8, G.NIGHT)
        flash = any(0 <= t.time[i] - s < .5 for s in t.cues[1:])
        for k, col in enumerate(COPPER): c.rect(0, 104 + 2 * k - 1, 160, 2, col if flash else (G.NIGHT, G.PLUM, G.INDIGO, G.INDIGO, G.INDIGO, G.PLUM, G.NIGHT)[k])
        E.chrome_art(c, t, i, fill=G.MINT); c.flip()
        for k, (nm, col, _) in enumerate(COLS): c.text(nm, X[k], 50, col, bold=True)
        for q in range(SHOWN + 1):
            rr = r + q - NOW; y = TOPY + q * ROW + 2 * int(np.sign(q - NOW))      # a gap either side of the play row
            if not 0 <= rr < len(t.rows) or t.rows[rr] < -.06: continue
            now = q == NOW; rel = rr - self.first; beat = rel % 4 == 0
            c.text("%02X" % (rel % 64), 6, y, G.INK if now else G.PAPER if beat else G.FOG, 2)
            if rr in self.cue_rows and not now: c.box(0, y - 2, 4, 16, G.MINT)
            for k, (nm, col, note) in enumerate(COLS):
                v = t.hits[rr, k] if k < 3 else t.lead[rr, 1]; on = v > 0 and (k < 3 or t.lead[rr, 0] > 0)
                if k == 3 and on and rr and t.lead[rr - 1, 0] == t.lead[rr, 0] and t.lead[rr, 1] <= t.lead[rr - 1, 1] * 1.1: on = False
                s = (note or E.note_name(t.lead[rr, 0])) if on else "---"
                c.text(s, X[k], y, G.INK if now else col if on else G.SLATE, 2)
                if on: h = 2 + int(12 * min(1, v)); c.box(X[k] + 40, y + 14 - h, 6, h, G.INK if now else col)
        rel = r - self.first
        # sine scroller on copper
        off = 320 - 2 * i % (12 * len(self.glyph) + 320)
        for k, m in enumerate(self.glyph):
            x = off + 12 * k
            if m is not None and -12 < x < 320: c.mask(m, x, 208 + int(round(3 * np.sin(x / 26))), G.PAPER)
        E.chrome_text(c, t, i, self.ch, self.name, plate=G.MINT)
        c.text("%02X" % max(0, rel // 64), 6, 24, G.MINT, 2); c.text("POS", 6, 50, G.FOG, bold=True)
        return c.px

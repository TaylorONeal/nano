"""The station's own test signal: a 24 second chiptune, synthesised here so nobody needs a
song to try this out. Original to the project, MIT. 120 BPM, 12 bars, a break at bar 5 and a
lift at bar 7. Nothing is written to disk."""
import numpy as np

SR, BPM, BARS = 44100, 120, 12
BEAT = 60 / BPM
N = int(SR * BEAT * 4 * BARS)


def _hz(m): return 440 * 2 ** ((m - 69) / 12)


def _add(buf, t, x):
    i = int(round(t * SR)); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n]


def _tone(m, dur, kind, vol, decay):
    t = np.arange(int(dur * SR)) / SR; ph = (_hz(m) * t) % 1
    w = np.where(ph < 0.25, 1.0, -0.33) if kind == "pulse" else 4 * np.abs(ph - 0.5) - 1
    env = np.exp(-t * decay) * np.minimum(1, t / 0.002) * np.minimum(1, (dur - t) / 0.004)
    return vol * w * env


def _kick():
    t = np.arange(int(0.22 * SR)) / SR
    return 0.95 * np.sin(2 * np.pi * (48 * t + 120 / 34 * (1 - np.exp(-34 * t)))) * np.exp(-t * 15)


def _noise(rng, dur, decay, vol, bright):
    x = rng.standard_normal(int(dur * SR))
    if bright: x = np.diff(np.diff(x, prepend=0), prepend=0) * 0.5
    return vol * x * np.exp(-np.arange(len(x)) / SR * decay)


ROOTS = [45, 45, 41, 43]                       # Am Am F G, one per bar
CHORD = {45: (69, 72, 76, 81), 41: (65, 69, 72, 77), 43: (67, 71, 74, 79)}
ARP = (0, 2, 1, 3, 2, 1, 3, 2)
HOOK = {0: 81, 3: 79, 6: 76, 8: 74, 11: 76, 14: 72}   # sixteenth: note


def demo_audio():
    """float32 mono at 44.1 kHz."""
    rng = np.random.RandomState(1986); out = np.zeros(N); s = BEAT / 4
    for bar in range(BARS):
        root = ROOTS[bar % 4]; t0 = bar * 4 * BEAT
        brk, lift = bar in (4, 5), bar >= 6
        for i in range(16):
            t = t0 + i * s
            if i % 4 == 0 and not brk: _add(out, t, _kick())
            if i in (4, 12) and (not brk or bar == 5): _add(out, t, _noise(rng, 0.16, 26, 0.26, False))
            if i % 4 == 2 and bar >= 1 and not brk: _add(out, t, _noise(rng, 0.05, 80, 0.20, True))
            if lift and i % 2 == 1: _add(out, t, _noise(rng, 0.03, 130, 0.09, True))
            if i % 2 == 0:
                _add(out, t, _tone(CHORD[root][ARP[i // 2]], 2 * s * .92, "pulse", 0.17 if brk else 0.11, 7))
            if i % 4 == 2 and not brk or brk and i == 0:
                _add(out, t, _tone(root - 12 * (not brk), (2 if not brk else 14) * s, "tri", 0.38, 3))
            if lift and i in HOOK:
                _add(out, t, _tone(HOOK[i] + (root - 45 if root != 45 else 0), 2.6 * s, "pulse", 0.17, 4))
    return (0.8 * out / np.abs(out).max()).astype(np.float32)


def at_half_rate(x):
    """44.1 kHz to 22.05 kHz with a proper low-pass, so the hiss does not fold back over the snare."""
    k = np.arange(-31, 32); h = np.sinc(k * .47) * np.hamming(63); h /= h.sum()
    return np.convolve(x, h, "same")[::2].astype(np.float32)

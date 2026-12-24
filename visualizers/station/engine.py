"""Listen first, draw second.

analyze() hears the whole track before a single frame exists: tempo, every beat, every drum
hit, the loud part, the ending. Channels then draw frame i knowing all of it. render() pipes
frames to ffmpeg as video an iPod nano 3G can play.
"""
import os, subprocess, sys
import numpy as np
from . import gfx

FPS = 30
SR = 22050
HOP = 245                 # 90 analysis steps a second, 3 per video frame
ASR = SR / HOP
WIN = 1024
BANDS = np.geomspace(35, 10500, 17)          # 16 log-spaced bands
NOTE = ("C-", "C#", "D-", "D#", "E-", "F-", "F#", "G-", "G#", "A-", "A#", "B-")


class Track:
    """What the engine knows. Per-frame arrays are indexed by video frame."""


def load(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode or not r.stdout:
        sys.exit("ffmpeg could not read audio from %s\n%s" % (path, r.stderr.decode(errors="replace").strip()))
    return np.frombuffer(r.stdout, np.float32)


def _spectra(x, n):
    """16 band energies and three drum-range spectral fluxes, at ASR steps a second."""
    f = np.fft.rfftfreq(WIN, 1 / SR); w = np.hanning(WIN).astype(np.float32)
    idx = [np.nonzero((f >= a) & (f < b))[0] for a, b in zip(BANDS[:-1], BANDS[1:])]
    idx = [i if len(i) else np.array([int(np.argmin(abs(f - (a * b) ** .5)))]) for i, a, b in zip(idx, BANDS, BANDS[1:])]
    drum = [(f >= 30) & (f < 130), (f >= 2000) & (f < 4500), (f >= 7000) & (f < 11000)]
    pad = np.concatenate([np.zeros(WIN // 2, np.float32), x, np.zeros(WIN, np.float32)])
    bands, flux, prev = np.zeros((n, 16), np.float32), np.zeros((n, 3), np.float32), None
    for s in range(0, n, 4096):                  # in chunks, so an hour-long mix fits in memory
        e = min(n, s + 4096)
        seg = np.lib.stride_tricks.as_strided(pad[s * HOP:], (e - s, WIN), (HOP * 4, 4))
        lin = np.abs(np.fft.rfft(seg * w, axis=1)).astype(np.float32); mag = np.log1p(20 * lin)
        for k, i in enumerate(idx): bands[s:e, k] = mag[:, i].mean(1)
        # Hits are judged on near-linear energy, so a soft bass note cannot pass for a kick.
        both = np.concatenate([lin[:, drum[0]], lin ** .8], 1); lo = int(drum[0].sum())
        d = np.maximum(0, np.diff(np.vstack([np.zeros_like(both[:1]) if prev is None else prev, both]), axis=0)); prev = both[-1:]
        flux[s:e, 0] = d[:, :lo].mean(1)
        for k in (1, 2): flux[s:e, k] = np.median(d[:, lo:][:, drum[k]], 1)   # noise fills every bin, a note only a few
    return bands, flux


def _norm(x, hi=99):
    top = np.percentile(x, hi, axis=0); return np.clip(x / np.maximum(top, 1e-6), 0, 1)


def _smooth(x, n):
    return np.convolve(x, np.ones(n) / n, "same") if n > 1 and len(x) > n else x


def _ceiling(f):
    """Loudest hit within about four seconds either side."""
    w = int(ASR * 2); n = -(-len(f) // w); top = np.array([f[i * w:(i + 1) * w].max() for i in range(n)])
    wide = np.max([np.pad(top, 2, mode="edge")[k:k + n] for k in range(5)], 0); return np.repeat(wide, w)[:len(f)]


def _tempo(env):
    """(bpm, confidence 0..1) from the autocorrelation of the onset envelope."""
    e = env - _smooth(env, int(ASR)); n = len(e)
    if n < ASR * 6 or e.std() < 1e-6: return 120.0, 0.0
    F = np.fft.rfft(e, 2 * n); ac = np.fft.irfft(F * np.conj(F))[:n]; ac = ac / ac[0]
    cand = np.arange(60, 200, 0.25); lag = 60 * ASR / cand; ax = np.arange(n)
    score = sum(np.interp(lag * k, ax, ac) / k ** .5 for k in (1, 2, 4)) * np.exp(-0.5 * (np.log2(cand / 122) / 0.7) ** 2)
    bpm = cand[int(np.argmax(score))]
    return float(bpm), float(np.clip(max(np.interp(60 * ASR / bpm * k, ax, ac) for k in (1, 2)) * 2.5, 0, 1))


def _beats(env, bpm):
    """Dynamic-programming beat tracker after Ellis (2007). Returns beat times in seconds."""
    p = 60 * ASR / bpm; n = len(env); e = env / max(env.std(), 1e-6)
    lo, hi = int(round(p * .6)), int(round(p * 1.6)); d = np.arange(lo, hi)
    pen = -120 * np.log(d / p) ** 2; best = e.astype(np.float64).copy(); back = np.full(n, -1)
    for i in range(lo, n):
        k = d[:np.searchsorted(d, i, "right")]
        c = best[i - k] + pen[:len(k)]; j = int(np.argmax(c))
        if c[j] > 0: best[i] += c[j]; back[i] = i - k[j]
    i = n - 1 - int(np.argmax(best[::-1][:hi])); out = []
    while i >= 0: out.append(i); i = back[i]
    return np.array(out[::-1]) / ASR


def _fill(beats, dur, per):
    """Extend the grid to both ends of the track."""
    head = np.arange(beats[0] - per, -per, -per)[::-1]; tail = np.arange(beats[-1] + per, dur + 9 * per, per)
    return np.concatenate([head, beats, tail])


def _peaks(x, thresh, gap):
    """Local maxima above a moving average, at least gap apart."""
    ok = (x[1:-1] >= x[:-2]) & (x[1:-1] > x[2:]) & (x[1:-1] > thresh[1:-1])
    out = []
    for i in np.nonzero(ok)[0] + 1:
        if out and i - out[-1] < gap:
            if x[i] > x[out[-1]]: out[-1] = i
        else: out.append(i)
    return np.array(out, int)


def analyze(x, title, bpm=None, offset=None):
    t = Track(); t.title = title; t.x = x; t.dur = len(x) / SR
    if t.dur < 2: sys.exit("That track is under two seconds. The station needs something to work with.")
    t.n = int(t.dur * FPS); m = int(t.dur * ASR)
    bands, flux = _spectra(x, m); fl = _norm(flux)
    env = _smooth(fl[:, 0] * 1.2 + fl[:, 1] + fl[:, 2] * .4, 3)

    # tempo and beats
    if bpm:
        t.bpm, t.sure = float(bpm), True; per = 60 / t.bpm
        if offset is None:                       # slide the grid to where the hits are
            ph = np.arange(0, per, 1 / ASR); g = np.arange(int(t.dur / per))[:, None] * per + ph
            offset = ph[int(np.argmax(np.interp(g, np.arange(m) / ASR, env).sum(0)))]
        beats = np.arange(offset % per, t.dur, per)
    else:
        guess, conf = _tempo(env); t.sure = conf > .35; per = 60 / guess
        beats = _beats(env, guess) if t.sure else np.arange(0, t.dur, per)
        if len(beats) < 4: beats, t.sure = np.arange(0, t.dur, per), False
        elif t.sure:
            k = np.arange(len(beats)); fit = np.polyfit(k, beats, 1)
            if np.abs(np.polyval(fit, k) - beats).max() < .035: beats = np.polyval(fit, k)  # machine-steady: use a ruler
            per = float(np.median(np.diff(beats)))
            hit = lambda at: np.interp(at, np.arange(m) / ASR, _smooth(fl[:, 0], 5)).mean()
            if hit(beats + per / 2) > 1.3 * hit(beats): beats = beats + per / 2      # locked to the offbeat: move over
        t.bpm = 60 / per
    t.beats = _fill(beats, t.dur, per)
    lev = _norm(bands).mean(1); at = lambda a, s: np.interp(s, np.arange(m) / ASR, a)
    kick_at = at(_smooth(fl[:, 0], 5), t.beats)
    down = int(np.argmax([kick_at[i::4].mean() + (.02 if abs(t.beats[i]) < per * .3 else 0) for i in range(4)]))
    first = next((i for i in range(len(t.beats)) if t.beats[i] > -per * .3), 0)
    if max(kick_at[i::4].mean() for i in range(4)) - np.mean(kick_at) < .08: down = first % 4   # no clear winner: count from the top
    t.down = down

    # per-frame clocks
    ft = np.arange(t.n) / FPS; t.time = ft
    bi = np.searchsorted(t.beats, ft + 1e-6, "right") - 1; bi = np.clip(bi, 0, len(t.beats) - 2)
    t.beat = bi; t.phase = np.clip((ft - t.beats[bi]) / (t.beats[bi + 1] - t.beats[bi]), 0, .9999)
    t.bar = np.maximum(0, (bi - down) // 4); t.inbar = (bi - down) % 4
    gaps = np.diff(t.beats); t.localbpm = 60 / np.array([np.median(gaps[max(0, i - 8):i + 9]) for i in range(len(gaps))])[bi]

    # rows: sixteenth notes, with what actually hit on each
    t.rows = np.interp(np.arange(4 * (len(t.beats) - 1)) / 4, np.arange(len(t.beats)), t.beats)
    t.row = np.clip(bi * 4 + (t.phase * 4).astype(int), 0, len(t.rows) - 1)
    t.hits = np.zeros((len(t.rows), 3), np.float32); t.onsets = []
    for k in range(3):
        f = fl[:, k]; thr = _smooth(f, int(ASR * 1.5)) * 1.4 + (.12, .15, .10)[k]
        thr = np.maximum(thr, (.62, .5, .11)[k] * _ceiling(f))      # and it has to hold its own against its neighbours
        pk = _peaks(f, thr, int(ASR * .07)); t.onsets.append(pk / ASR)
        j = np.clip(np.searchsorted(t.rows, pk / ASR + per / 8) - 1, 0, len(t.rows) - 1)
        np.maximum.at(t.hits[:, k], j, f[pk])
    t.lead = _lead(x, t.rows, per / 4)

    # levels per frame: fast up, slow down
    fi = np.minimum((ft * ASR).astype(int), m - 1)
    b = _norm(np.maximum(0, bands - np.percentile(bands, 10, axis=0))) ** 1.4
    pk = np.maximum(b[fi], np.maximum(b[np.minimum(fi + 1, m - 1)], b[np.minimum(fi + 2, m - 1)]))
    t.bands = _release(pk, .80); t.caps = _release(pk, .955)
    t.bass = _release(pk[:, :4].mean(1)[:, None], .9)[:, 0]
    t.slow = _release(pk[:, :5].mean(1)[:, None], .985)[:, 0]; t.high = t.bands[:, 12:].mean(1)

    # loudness per bar, section cues
    ba = max(1, (t.bar.max() + 1)); t.nbars = int(ba)
    feat = np.array([np.append(b[fi[t.bar == k]].mean(0), 2 * lev[fi[t.bar == k]].mean()) if (t.bar == k).any() else np.zeros(17) for k in range(ba)])
    t.barloud = _norm(feat[:, -1], 100); t.barbass = _norm(feat[:, :4].mean(1), 100)
    t.cues = _cues(feat, t); t.section = np.searchsorted(t.cues, ft + 1e-6, "right") - 1
    return t


def _release(x, k):
    y = x.copy()
    for i in range(1, len(y)): y[i] = np.maximum(x[i], y[i - 1] * k)
    return y


def _cues(feat, t):
    """Up to 8 section starts: bars where the sound before and after differs most."""
    n = len(feat); start = lambda b: float(t.beats[min(len(t.beats) - 1, t.down + 4 * b)])
    nov = np.zeros(n)
    for w in (2, 4, 8):
        for b in range(1, n):
            nov[b] += np.linalg.norm(feat[b:b + w].mean(0) - feat[max(0, b - w):b].mean(0))
    gap = max(2, n // 24); picks = []
    for b in np.argsort(-nov):
        if len(picks) == 7 or nov[b] < .3 * nov.max() or nov.max() < 1e-6: break
        if b >= gap and n - b >= min(2, gap) and all(abs(b - p) >= gap for p in picks): picks.append(int(b))
    return np.array([0.0] + sorted(max(0.0, start(b)) for b in picks))


def _lead(x, rows, step):
    """(midi note or 0, strength) per row: the strongest spectral peak from A2 to A6."""
    N = 4096; f = np.fft.rfftfreq(N, 1 / SR); lo, hi = np.searchsorted(f, [108, 1780]); w = np.hanning(N)
    pad = np.concatenate([x, np.zeros(N, np.float32)]); out = np.zeros((len(rows), 2), np.float32)
    for i, s in enumerate(rows):
        if s < -step / 2: continue
        a = int(max(0, s + step * .1) * SR); seg = pad[a:a + max(512, int(step * SR * .95))]
        if len(seg) < 512: continue
        seg = seg * np.hanning(len(seg)); mag = np.abs(np.fft.rfft(seg, N)); k = lo + int(np.argmax(mag[lo:hi]))
        a_, b_, c_ = mag[k - 1:k + 2]; den = a_ - 2 * b_ + c_
        hz = (k + (0.5 * (a_ - c_) / den if den else 0)) * SR / N
        if not hz > 50: continue
        out[i] = 69 + 12 * np.log2(hz / 440), b_
    out[:, 1] = _norm(out[:, 1], 97); out[out[:, 1] < .12, 0] = 0; out[:, 0] = np.round(out[:, 0]); return out


def note_name(m): return NOTE[int(m) % 12] + str(int(m) // 12 - 1)


def overview(t, cols, a=0.0, b=None):
    """cols x 3 (bass, mid, high) peak envelope between two times, each 0..1."""
    b = b or t.dur; edges = np.linspace(a, b, cols + 1)
    if not hasattr(t, "_three"):
        X, n, pad, env = t.x, 64, 64, []
        lp = lambda s, k: np.convolve(s, np.ones(k) / k, "same")
        for p in range(0, len(X) // n * n, n << 14):      # in chunks with some overlap: an hour at once needs gigabytes
            q = min(p + (n << 14), len(X) // n * n); lo = max(0, p - pad); s = X[lo:q + pad]
            low = lp(lp(s, 61), 61); smooth = lp(s, 7)
            env.append(np.stack([np.abs(y[p - lo:q - lo]).reshape(-1, n).max(1) for y in (low, smooth - low, s - smooth)], 1))
        env = np.concatenate(env)
        t._three = (env / np.maximum(np.percentile(env, 99.5, axis=0), 1e-6)).clip(0, 1); t._three_sr = SR / n
    e, sr = t._three, t._three_sr; i = np.clip((edges * sr).astype(int), 0, len(e) - 1)
    return np.array([e[p:max(p + 1, q)].max(0) for p, q in zip(i[:-1], i[1:])])


# ---- encoding ---------------------------------------------------------------
def video_args():
    """Strict target by default; NANO_PROFILE=wide uses more of the nano 3G's published range."""
    wide = os.environ.get("NANO_PROFILE") == "wide"
    lv, br, mx, buf = ("3.0", "1200k", "1400k", "1400k") if wide else ("1.3", "640k", "768k", "1536k")
    return ["-c:v", "libx264", "-preset", "slow", "-profile:v", "baseline", "-level", lv, "-refs", "1", "-bf", "0",
            "-pix_fmt", "yuv420p", "-colorspace", "smpte170m", "-color_range", "tv", "-b:v", br, "-maxrate", mx, "-bufsize", buf,
            "-g", "60", "-threads", "4", "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "128k", "-ar", "44100", "-ac", "2"]


def render(t, frame, out, audio=None, raw=None, quiet=False):
    """frame(i) returns a 240x320 index array. audio is a path, or raw is 44.1 kHz float mono."""
    tmp = out + ".part"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "320x240", "-r", str(FPS), "-i", "pipe:0"]
    r = None
    if raw is not None:
        r, wfd = os.pipe(); cmd += ["-f", "f32le", "-ar", "44100", "-ac", "1", "-i", "pipe:%d" % r]
    else: cmd += ["-i", audio]
    cmd += ["-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1", "-vf", "scale=out_color_matrix=bt601:flags=neighbor"] + video_args()
    cmd += ["-metadata", "title=" + t.title, "-t", "%.3f" % (t.n / FPS), "-movflags", "+faststart", "-f", "mp4", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, pass_fds=[r] if r is not None else [])
    if r is not None:
        import threading
        os.close(r)
        def feed():
            try:
                with os.fdopen(wfd, "wb") as f: f.write(raw.tobytes())
            except BrokenPipeError: pass
        threading.Thread(target=feed, daemon=True).start()
    try:
        for i in range(t.n):
            p.stdin.write(gfx.rgb(frame(i)).tobytes())
            if not quiet and sys.stderr.isatty() and i % 60 == 0:
                k = 30 * i // t.n; print("\r  [%s%s] %3d%%" % ("#" * k, "." * (30 - k), 100 * i // t.n), end="", file=sys.stderr)
        p.stdin.close()
    except BrokenPipeError: pass
    if p.wait():
        if os.path.exists(tmp): os.remove(tmp)
        sys.exit("ffmpeg stopped before the video was finished. Its message is above.")
    os.replace(tmp, out)
    if not quiet: print(("\r" if sys.stderr.isatty() else "") + "  wrote %s (%.1f MB, %d:%02d)" % (out, os.path.getsize(out) / 1e6, t.dur // 60, t.dur % 60) + " " * 12, file=sys.stderr)


# ---- station chrome, shared by every channel --------------------------------
def chrome_art(c, t, i, bar=gfx.SLATE, fill=gfx.PAPER, cue=gfx.AMBER):
    """Bottom progress bar with cue ticks, drawn on the art grid."""
    c.rect(0, 117, 160, 3, bar); c.rect(0, 118, int(160 * (i + 1) / t.n), 2, fill)
    for s in t.cues[1:]: c.rect(int(160 * s / t.dur), 117, 1, 3, cue)


def chrome_text(c, t, i, ch, name, ink=gfx.INK, plate=gfx.AMBER, fg=gfx.PAPER, bg=gfx.INK):
    c.box(0, 0, 320, 16, bg); w = gfx.text_w(ch + " " + name, 1, True) + 8
    c.box(0, 0, w, 16, plate); c.text(ch + " " + name, 4, 5, ink, bold=True)
    s = int(t.time[i]); left = "%d:%02d" % (s // 60, s % 60)
    c.text(left, 316, 5, fg, bold=True, align="r")
    room = (320 - w - gfx.text_w(left, 1, True) - 24) // 6; ti = t.title.upper()
    c.text(ti if len(ti) <= room else ti[:room - 1] + ".", w + 8, 5, fg)

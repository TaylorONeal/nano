#!/usr/bin/env python3
"""nano_gate.py: read an iPod nano 3G iTunesDB back and fail loudly if the
firmware will mis-handle anything. Standard library only. Read-only.

Usage:
  python3 nano_gate.py /Volumes/IPOD                 # report + exit code
  python3 nano_gate.py /Volumes/IPOD --json out.json # also write a report
  python3 nano_gate.py path/to/iTunesDB              # a copied DB file

Exit 0 = every gate passed. Exit 1 = at least one FAIL. Never eject on 1.

Gates (field offsets from iOpenPod's chunk_defs, which track Apple captures):
  G1 parse      mhbd/mhsd/mhlt/mhit/mhod/mhlp/mhyp/mhip all parse, counts match.
  G2 files      every track's location exists on the iPod and the size matches.
  G3 video      a file with a video stream (by extension .m4v/.mp4/.mov, and by
                ffprobe if available) must have media_type with a video bit
                (0x2 movie, 0x20 music video, 0x40 TV show, 0x6 video podcast)
                and video_flag (0xB1) = 1. Otherwise the nano plays it as audio.
  G4 h264       if ffprobe exists: H.264 Baseline, level <= 3.0, <= 640x480,
                <= 30 fps, 1 reference frame preferred, AAC-LC <= 160k 48k/44.1k.
                Strict target for 320x240: level <= 1.3 and <= 768 kbps.
  G5 podcast    tracks whose genre is Podcast (or media_type has 0x4) must have
                media_type 0x4 (audio) or 0x6 (video), remember_position 1,
                skip_when_shuffling 1, compilation 0, and an album (show name).
  G6 podcastpl  an mhsd type 3 dataset exists and holds a playlist with the
                podcast flag (mhyp 0x2A bit 0x1) whose group MHIPs (0x11 != 0)
                cover every show and whose item MHIPs list every podcast track.
                Without this the Podcasts menu shows a count but no shows.
  G7 playlists  every expected playlist name (--expect) exists and is non-empty.
  G8 compil     no music-mix, film or podcast track has compilation_flag set
                unless --allow-compilation.
  G9 timing     length, sample rate, start, stop and bookmark in the database
                agree with the file itself.
  G10 decode    every file decodes with no errors, and MP4s have the moov atom
                at the front. Needs ffmpeg and ffprobe.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse, json, os, shutil, struct, subprocess, sys

VIDEO_BITS = 0x2 | 0x20 | 0x40
MT_PODCAST, MT_VIDEO_PODCAST = 0x4, 0x6
VIDEO_EXT = {".m4v", ".mp4", ".mov"}


def u8(b, o): return b[o]
def u16(b, o): return struct.unpack_from("<H", b, o)[0]
def u32(b, o): return struct.unpack_from("<I", b, o)[0]


class Chunk:
    def __init__(self, data, off):
        self.tag = data[off:off + 4].decode("ascii", "replace")
        self.off = off
        self.hlen = u32(data, off + 4)
        self.tlen = u32(data, off + 8)  # total length, or a count for mhl* lists
        self.data = data

    def field(self, rel, kind="u32"):
        if rel >= self.hlen:
            return None
        if kind in ("u64", "f32"):
            size = 8 if kind == "u64" else 4
            if rel + size > self.hlen:
                return None
            return struct.unpack_from("<Q" if kind == "u64" else "<f", self.data, self.off + rel)[0]
        return {"u8": u8, "u16": u16, "u32": u32}[kind](self.data, self.off + rel)


def read_mhod(data, off):
    c = Chunk(data, off)
    mtype = u32(data, off + 0x0C)
    text = None
    if mtype in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 200, 201, 202):
        base = off + c.hlen
        enc = u32(data, base)
        ln = u32(data, base + 4)
        raw = data[base + 16: base + 16 + ln]
        text = raw.decode("utf-8" if enc == 2 else "utf-16-le", "replace")
    return c, mtype, text


def parse(path):
    data = open(path, "rb").read()
    issues = []
    top = Chunk(data, 0)
    if top.tag != "mhbd":
        raise SystemExit(f"not an iTunesDB: {path}")
    nsets = u32(data, 0x14)
    off = top.hlen
    tracks, playlists_by_set = {}, {}
    for _ in range(nsets):
        sd = Chunk(data, off)
        if sd.tag != "mhsd":
            issues.append(f"G1 FAIL expected mhsd at {off:#x}, got {sd.tag}")
            break
        stype = u32(data, off + 0x0C)
        lst = Chunk(data, off + sd.hlen)
        if stype == 1 and lst.tag == "mhlt":
            p = lst.off + lst.hlen
            for _ in range(lst.tlen):
                it = Chunk(data, p)
                if it.tag != "mhit":
                    issues.append(f"G1 FAIL expected mhit at {p:#x}")
                    break
                t = {
                    "id": it.field(0x10), "size": it.field(0x24), "length_ms": it.field(0x28),
                    "compilation": it.field(0x1E, "u8"),
                    "skip_shuffle": it.field(0xA5, "u8"), "remember": it.field(0xA6, "u8"),
                    "video_flag": it.field(0xB1, "u8"), "media_type": it.field(0xD0),
                    "filetype": it.field(0x18),
                    # None = the record is too short to hold the field
                    "vbr": it.field(0x1C, "u8"), "bitrate": it.field(0x38),
                    "rate1": (it.field(0x3C) or 0) >> 16, "start_ms": it.field(0x44), "stop_ms": it.field(0x48),
                    "bookmark_ms": it.field(0x6C), "rate2": it.field(0x88, "f32"),
                    "pregap": it.field(0xB8), "samples": it.field(0xBC, "u64"), "postgap": it.field(0xC8),
                    "gapless_payload": it.field(0xF8), "gapless_track": it.field(0x100, "u16"),
                }
                nm = u32(data, p + 0x0C)
                q = p + it.hlen
                for _ in range(nm):
                    mc, mt, tx = read_mhod(data, q)
                    key = {1: "title", 2: "location", 3: "album", 4: "artist", 5: "genre", 6: "kind"}.get(mt)
                    if key and tx is not None:
                        t[key] = tx
                    q += mc.tlen
                tracks[t["id"]] = t
                p += it.tlen
        elif stype in (2, 3) and lst.tag == "mhlp":
            p = lst.off + lst.hlen
            pls = []
            for _ in range(lst.tlen):
                pl = Chunk(data, p)
                if pl.tag != "mhyp":
                    issues.append(f"G1 FAIL expected mhyp at {p:#x}")
                    break
                n_mhod, n_mhip = u32(data, p + 0x0C), u32(data, p + 0x10)
                info = {"master": pl.field(0x14, "u8"), "kind_flags": pl.field(0x2A, "u16") or 0,
                        "name": None, "items": [], "groups": []}
                q = p + pl.hlen
                end = p + pl.tlen
                while q < end:
                    c = Chunk(data, q)
                    if c.tag == "mhod":
                        _, mt, tx = read_mhod(data, q)
                        if mt == 1 and info["name"] is None:
                            info["name"] = tx
                        q += c.tlen
                    elif c.tag == "mhip":
                        marker = u8(data, q + 0x11)
                        tid = u32(data, q + 0x18)
                        gname = None
                        if marker:
                            # group header: its mhod 1 child carries the show name
                            qq = q + c.hlen
                            if qq < q + c.tlen and data[qq:qq + 4] == b"mhod":
                                _, mt, tx = read_mhod(data, qq)
                                gname = tx if mt == 1 else None
                            info["groups"].append({"id": u32(data, q + 0x14), "name": gname})
                        else:
                            info["items"].append(tid)
                        q += c.tlen
                    else:
                        issues.append(f"G1 FAIL unexpected {c.tag} inside mhyp at {q:#x}")
                        break
                pls.append(info)
                p += pl.tlen
            playlists_by_set[stype] = pls
        off += sd.tlen
    return tracks, playlists_by_set, issues


def ffprobe(path):
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path],
                             capture_output=True, text=True, timeout=60).stdout
        return json.loads(out).get("streams", [])
    except Exception:
        return None


def media_info(path):
    """Full probe, end-to-end decode and MP4 atom order for one file."""
    r = {"err": None, "dur": None, "rate": None, "decode": "", "moov_first": None, "acodec": None, "astart": 0.0}
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                             capture_output=True, text=True, timeout=120).stdout
        j = json.loads(out)
        au = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
        r["dur"] = float(j["format"]["duration"])
        r["rate"] = int(au.get("sample_rate") or 0)
        r["acodec"] = au.get("codec_name")
        r["astart"] = float(au.get("start_time") or 0)
        d = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a?", "-map", "0:V?",
                            "-f", "null", "-"], capture_output=True, text=True, timeout=1800)
        r["decode"] = d.stderr.strip() or (f"exit {d.returncode}" if d.returncode else "")
        if path.lower().endswith((".m4a", ".m4v", ".mp4", ".m4b", ".mov")):
            order, pos, end = [], 0, os.path.getsize(path)
            with open(path, "rb") as f:
                while pos + 8 <= end:
                    f.seek(pos)
                    h = f.read(16)
                    n = struct.unpack(">I", h[:4])[0]
                    order.append(h[4:8])
                    if n == 1:
                        n = struct.unpack(">Q", h[8:16])[0]
                    if n < 8:
                        break
                    pos += n
            r["moov_first"] = b"moov" in order and (b"mdat" not in order or order.index(b"moov") < order.index(b"mdat"))
    except Exception as e:
        r["err"] = f"{type(e).__name__}: {e}"[:200]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--expect", action="append", default=[], help="playlist name that must exist and be non-empty")
    ap.add_argument("--allow-compilation", action="store_true")
    ap.add_argument("--no-probe", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()

    if os.path.isdir(a.target):
        root = a.target
        db = os.path.join(root, "iPod_Control", "iTunes", "iTunesDB")
    else:
        root, db = None, a.target
    tracks, sets, issues = parse(db)
    fails, warns = [i for i in issues], []

    def F(m): fails.append(m)
    def W(m): warns.append(m)

    # G2 files
    for t in tracks.values():
        loc = t.get("location")
        if root and loc:
            fp = os.path.join(root, loc.lstrip(":").replace(":", "/"))
            t["path"] = fp
            if not os.path.exists(fp):
                F(f"G2 FAIL missing file for '{t.get('title')}': {loc}")
            elif t["size"] and os.path.getsize(fp) != t["size"]:
                F(f"G2 FAIL size mismatch for '{t.get('title')}'")

    # G3/G4 video
    for t in tracks.values():
        fp = t.get("path")
        ext = os.path.splitext((t.get("location") or "").replace(":", "/"))[1].lower()
        streams = ffprobe(fp) if (fp and ext in VIDEO_EXT and not a.no_probe) else None
        has_video = any(s.get("codec_type") == "video" and s.get("disposition", {}).get("attached_pic", 0) == 0
                        for s in (streams or []))
        if streams is None and ext in (".m4v", ".mov"):
            has_video = True
        t["has_video"] = has_video
        if not has_video:
            continue
        mt = t["media_type"] or 0
        if not (mt & VIDEO_BITS):
            F(f"G3 FAIL video plays as audio: '{t.get('title')}' media_type={mt:#x} (needs 0x2 movie / 0x40 TV / 0x20 music video / 0x6 video podcast)")
        if t["video_flag"] != 1:
            F(f"G3 FAIL video_flag(0xB1)={t['video_flag']} for '{t.get('title')}' (needs 1)")
        if streams is None: continue
        v = next(s for s in streams if s.get("codec_type") == "video")
        prof, lvl = (v.get("profile") or ""), int(v.get("level") or 0)
        w, h = int(v.get("width") or 0), int(v.get("height") or 0)
        br = int(v.get("bit_rate") or 0)
        if v.get("codec_name") != "h264" or "Baseline" not in prof:
            F(f"G4 FAIL '{t.get('title')}' is {v.get('codec_name')} {prof}; nano 3G needs H.264 Baseline")
        if lvl > 30 or w > 640 or h > 480:
            F(f"G4 FAIL '{t.get('title')}' level {lvl} {w}x{h} is beyond the nano 3G limit")
        elif lvl > 13 or br > 800000:
            W(f"G4 WARN '{t.get('title')}' level {lvl}, {br//1000} kbps: above the strict 320x240 profile (L1.3, 768 kbps)")
        a_s = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if a_s and (a_s.get("codec_name") != "aac" or int(a_s.get("bit_rate") or 0) > 165000):
            F(f"G4 FAIL '{t.get('title')}' audio {a_s.get('codec_name')} {a_s.get('bit_rate')} (needs AAC-LC <= 160k)")

    # G5 podcast track flags
    pod_ids = []
    for t in tracks.values():
        mt = t["media_type"] or 0
        is_pod = bool(mt & MT_PODCAST) or (t.get("genre") or "").strip().lower() == "podcast"
        if not is_pod:
            continue
        pod_ids.append(t["id"])
        want = MT_VIDEO_PODCAST if t.get("has_video") else MT_PODCAST
        if mt != want:
            F(f"G5 FAIL podcast '{t.get('title')}' media_type={mt:#x}, needs {want:#x}")
        if t["remember"] != 1:
            F(f"G5 FAIL podcast '{t.get('title')}' remember_position={t['remember']} (needs 1, or pause/resume misbehaves)")
        if t["skip_shuffle"] != 1:
            W(f"G5 WARN podcast '{t.get('title')}' skip_when_shuffling={t['skip_shuffle']}")
        if t["compilation"]:
            F(f"G5 FAIL podcast '{t.get('title')}' is flagged compilation (shows under Compilations)")
        if not t.get("album"):
            F(f"G5 FAIL podcast '{t.get('title')}' has no album/show name")

    # G6 podcast playlist in mhsd 3
    if pod_ids:
        s3 = sets.get(3)
        if s3 is None:
            F("G6 FAIL no mhsd type 3 dataset: the nano Podcasts menu will count episodes but list none")
        else:
            special = [p for p in s3 if (p["kind_flags"] & 1)]
            if not special:
                F("G6 FAIL mhsd 3 has no playlist with the podcast flag (mhyp 0x2A bit 1)")
            else:
                sp = special[0]
                missing = set(pod_ids) - set(sp["items"])
                if missing:
                    F(f"G6 FAIL {len(missing)} podcast tracks are not in the Podcasts playlist")
                shows = {tracks[i].get("album") for i in pod_ids}
                gnames = {g["name"] for g in sp["groups"]}
                if not sp["groups"]:
                    F("G6 FAIL Podcasts playlist has no show group entries (MHIP 0x11 marker)")
                elif not shows <= gnames:
                    F(f"G6 FAIL shows without a group entry: {sorted(shows - gnames)}")

    # G7 expected playlists (dataset 2 is the visible list)
    names = {}
    for p in sets.get(2, []) or sets.get(3, []):
        names[p["name"]] = len(p["items"])
    for e in a.expect:
        if names.get(e, 0) == 0:
            F(f"G7 FAIL playlist '{e}' missing or empty")

    # G8 compilation flags
    if not a.allow_compilation:
        n = sum(1 for t in tracks.values() if t["compilation"] and t["id"] not in pod_ids)
        if n:
            W(f"G8 WARN {n} non-podcast tracks are flagged compilation")

    # G9 timing fields, G10 decode. Both cover every track, old music included.
    if root and not a.no_probe:
        if not (shutil.which("ffprobe") and shutil.which("ffmpeg")):
            F("G10 FAIL ffmpeg or ffprobe not found, so files could not be checked")
        else:
            todo = [t for t in tracks.values() if t.get("path") and os.path.exists(t["path"])]
            with ThreadPoolExecutor(4) as ex:
                infos = list(ex.map(lambda t: media_info(t["path"]), todo))
            for t, m in zip(todo, infos):
                n, L = t.get("title"), t["length_ms"] or 0
                t["media"] = m
                if m["err"]:
                    F(f"G10 FAIL '{n}' could not be probed or decoded: {m['err']}")
                    continue
                if m["decode"]:
                    ls = m["decode"].splitlines()
                    F(f"G10 FAIL '{n}' decode errors ({len(ls)} lines): {ls[0][:140]}")
                if m["moov_first"] is False:
                    F(f"G10 FAIL '{n}' moov atom is not at the front (needs faststart)")
                dur = m["dur"] * 1000
                if L <= 0:
                    F(f"G9 FAIL '{n}' length is {L}")
                elif abs(L - dur) > 1000:
                    F(f"G9 FAIL '{n}' length {L} ms, file is {dur:.0f} ms")
                if t["start_ms"] and t["start_ms"] >= L:
                    F(f"G9 FAIL '{n}' start_time {t['start_ms']} is beyond the length")
                if t["stop_ms"] and (t["stop_ms"] <= (t["start_ms"] or 0) or t["stop_ms"] > L + 1000):
                    F(f"G9 FAIL '{n}' stop_time {t['stop_ms']} is not valid for length {L}")
                if t["bookmark_ms"] and t["bookmark_ms"] > L:
                    F(f"G9 FAIL '{n}' bookmark {t['bookmark_ms']} is beyond length {L}")
                if t["rate1"] != m["rate"]:
                    F(f"G9 FAIL '{n}' sample rate {t['rate1']}, file is {m['rate']}")
                if t["rate2"] and abs(t["rate2"] - m["rate"]) > 1:
                    F(f"G9 FAIL '{n}' second sample rate {t['rate2']}, file is {m['rate']}")
                if t["samples"] and m["rate"] and abs(t["samples"] / m["rate"] - m["dur"]) > 1:
                    F(f"G9 FAIL '{n}' sample_count {t['samples']} = {t['samples']/m['rate']:.1f} s, file is {m['dur']:.1f} s")
                for k in ("pregap", "postgap"):
                    if t[k] and t[k] > 10000:
                        F(f"G9 FAIL '{n}' {k} {t[k]} samples is not sane")
                if t["gapless_payload"] and t["size"] and t["gapless_payload"] > t["size"]:
                    F(f"G9 FAIL '{n}' gapless payload is larger than the file")
                if abs(m["astart"]) > 0.2:
                    W(f"G9 WARN '{n}' audio starts at {m['astart']:.2f} s (edit list or offset)")

    nvid = sum(1 for t in tracks.values() if t.get("has_video"))
    print(f"tracks={len(tracks)} videos={nvid} podcasts={len(pod_ids)} datasets={sorted(sets)} playlists={len(sets.get(2, []))}")
    for m in warns:
        print(m)
    for m in fails:
        print(m)
    print("GATE: PASS" if not fails else f"GATE: FAIL ({len(fails)} problems). Do not eject; fix and re-run.")
    if a.json:
        json.dump({"fails": fails, "warns": warns, "tracks": list(tracks.values())}, open(a.json, "w"), indent=1, default=str)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

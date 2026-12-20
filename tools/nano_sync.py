#!/usr/bin/env python3
"""One careful sync for an iPod nano 3rd gen, using iOpenPod's engine. See docs/sync.md.

  nano_sync.py --src MUSIC --src VIDEOS --backups DIR
        back up the database, gate it, plan, show the plan. Writes nothing to the iPod.
  ... --go            the same, then sync, set video/podcast fields, gate again.
  ... --go --eject    also eject, only if the last gate passes.

Run it with iOpenPod's own Python. Name EVERY folder you sync from, every time:
a folder you leave out looks like music you deleted. The tool stops by itself if
music would be removed, or if a video or podcast would be removed and not re-added.
"""
import argparse, collections, datetime, hashlib, os, pathlib, pickle, re, shutil, subprocess, sys, time
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nano_dbversion  # must load before any write: fixes the database version
ap = argparse.ArgumentParser()
ap.add_argument("--ipod", default="/Volumes/IPOD")
ap.add_argument("--src", action="append", required=True, metavar="DIR", help="source folder; repeat for each one")
ap.add_argument("--backups", required=True, metavar="DIR", help="where database backups and gate reports go (not on the iPod)")
ap.add_argument("--fpcalc", default=shutil.which("fpcalc"), help="path to Chromaprint's fpcalc")
ap.add_argument("--go", action="store_true")
ap.add_argument("--eject", action="store_true")
ap.add_argument("--replace", action="append", default=[], metavar="TITLE", help="music track whose source file was deliberately replaced; only these may change")
a = ap.parse_args()
IP, OUT = a.ipod.rstrip("/"), pathlib.Path(a.backups).expanduser().resolve()
DB = IP + "/iPod_Control/iTunes/iTunesDB"
SRC = [str(pathlib.Path(p).expanduser().resolve()) for p in a.src]
FP = a.fpcalc
VIDEO = (".m4v", ".mp4", ".mov")

def stop(msg): raise SystemExit(f"\nSTOPPED: {msg}\nDo not eject until this is sorted out.")
if not os.path.ismount(IP): stop(f"{IP} is not mounted")
if not FP or not os.path.isfile(FP): stop("fpcalc not found; brew install chromaprint, or pass --fpcalc")
if OUT.is_relative_to(pathlib.Path(IP).resolve()): stop("--backups must not be on the iPod")
for p in SRC:
    if not os.path.isdir(p) or not os.listdir(p): stop(f"source folder missing or empty: {p}")

import iopenpod.device.filesystem_profile as _fp
_orig = subprocess.run
def _run(*x, **k):  # disk checks can take over the stock timeout on this old device
    if k.get("timeout") and k["timeout"] < 60: k["timeout"] = 60
    return _orig(*x, **k)
_fp.subprocess.run = _run
from iopenpod.sync.core import SyncEngine, EngineRequest, EngineOperation, EngineOptions
from iopenpod.itunesdb_parser.ipod_library import load_ipod_library
from iopenpod.device import identify_ipod_at_path, set_current_device
from iopenpod.sync import quick_writes as q

def device():
    d = identify_ipod_at_path(IP)
    if not d: stop("could not identify the iPod")
    if "nano" not in str(d.model_family).lower() or "3" not in str(d.generation): stop(f"not the nano 3G: {d.model_family} {d.generation}")
    set_current_device(d); return d

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def backup():
    dst = OUT / f"backup-db-{datetime.datetime.now():%Y%m%d-%H%M}"
    if dst.exists(): dst = dst.with_name(f"{dst.name}-{int(time.time())%60:02d}")
    n = 0
    for sub in ("iTunes", "Artwork", "Device"):
        src = pathlib.Path(IP, "iPod_Control", sub)
        for f in src.rglob("*") if src.is_dir() else []:
            if f.is_file() and not f.name.startswith("._"):
                t = dst / sub / f.relative_to(src); t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, t)
                if sha(f) != sha(t): stop(f"backup copy differs: {f}")
                n += 1
    print(f"backup: {n} files copied and checked in {dst}"); return dst

# every .m3u next to a folder is a playlist that has to exist on the iPod
expect = sorted({p.stem for r in SRC for p in pathlib.Path(r).glob("*.m3u") if not p.name.startswith("._")})
def gate(where, name):
    cmd = [sys.executable, str(HERE / "nano_gate.py"), IP, "--json", str(where / f"{name}.json")]
    for e in expect: cmd += ["--expect", e]
    r = _orig(cmd, capture_output=True, text=True); txt = r.stdout + r.stderr
    (where / f"{name}.txt").write_text(txt)
    c = collections.Counter(" ".join(l.split()[:2]) for l in txt.splitlines() if " FAIL " in f" {l} " and l.strip()[:1] == "G" and not l.startswith("GATE"))
    print(f"{name}: exit {r.returncode}", dict(c) or "no failures", "|", txt.strip().splitlines()[-1][:160]); return r.returncode == 0

def norm(n): return re.sub(r"[^a-z0-9]+", " ", str(n).lower()).strip()
NAMES = {norm(e): e for e in expect}

def music(data):
    """Everything that must not change on a sync: the music, its artwork and the order of its playlists."""
    by_id = {t["track_id"]: t for t in data["mhlt"]}
    keep = {t["db_track_id"]: tuple(t.get(k) or 0 for k in ("Title", "Artist", "Album", "Genre", "Location", "length", "size", "track_number", "media_type", "artwork_count")) for t in data["mhlt"] if not ours(t)}
    lists = {}
    for r in data.get("mhlp") or []:
        ids = [by_id[i["track_id"]]["db_track_id"] for i in r.get("items") or [] if i.get("track_id") in by_id]
        ids = [i for i in ids if i in keep]
        if ids and not r.get("master_flag"): lists[norm(r.get("Title"))] = ids
    return keep, lists

def ours(t):
    return str(t.get("Genre")) == "Podcast" or str(t.get("Location", "")).lower().endswith(VIDEO)

def make_plan(ident):
    data = load_ipod_library(DB, merge_playcounts=True); tracks = data.get("mhlt") or []
    rows = [r for k in ("mhlp", "mhlp_podcast", "mhlp_smart") for r in data.get(k) or []]
    opts = EngineOptions(supports_video=True, supports_podcast=True, supports_photo=False, fpcalc_path=FP)
    return tracks, SyncEngine().compute_plan(EngineRequest(operation=EngineOperation.PLAN, ipod_path=IP, pc_folders=tuple(SRC), ipod_tracks=tuple(tracks), existing_playlists=tuple(rows), options=opts, progress_callback=lambda p: None, is_cancelled=lambda: False))

def inspect(p, tracks):
    for k in ("to_add", "to_remove", "to_update_file", "to_update_metadata", "to_update_artwork", "playlists_to_add", "playlists_to_edit", "playlists_to_remove", "fingerprint_errors", "_integrity_removals", "duplicates", "unresolved_collisions"):
        v = getattr(p, k, None)
        if v: print(f"  {k}: {len(v)}")
    adds = [x.pc_track.relative_path for x in p.to_add]
    for x in adds: print("  + ", x)
    bad = []; gone = collections.Counter()
    for x in p.to_remove:
        t = x.ipod_track or {}; print("  - ", t.get("Title"), "|", t.get("Genre"), "|", t.get("Location"))
        if not ours(t): bad.append(f"would remove music: {t.get('Title')}")
        gone[str(t.get("Title"))] += 1
    back = collections.Counter(str(getattr(x.pc_track, "title", "")) for x in p.to_add)
    for t, n in gone.items():
        if back[t] < n: bad.append(f"removed but not added back: {t}")
    for k in ("playlists_to_remove", "fingerprint_errors", "_integrity_removals", "unresolved_collisions"):
        if getattr(p, k, None): bad.append(f"{k} is not empty")
    swaps = collections.Counter(str((x.ipod_track or {}).get("Title")) for x in p.to_update_file if not ours(x.ipod_track or {}))
    for t, n in swaps.items(): print("  ~ ", t)
    if swaps != collections.Counter(a.replace): bad.append(f"music files to replace are {dict(swaps)}, expected exactly {a.replace}")
    if bad: stop("\n  ".join(["the plan is not safe:"] + bad))
    n = len(tracks) - len(p.to_remove) + len(p.to_add); print(f"  tracks: {len(tracks)} now, {n} after"); return n

def execute(p, ident):
    from iopenpod.sync.mapping import MappingManager
    m = getattr(p, "mapping", None) or MappingManager(IP).load()
    opts = EngineOptions(supports_video=True, supports_podcast=True, supports_photo=False, dry_run=False, fpcalc_path=FP, compute_sound_check=True)
    r = SyncEngine().execute_plan(EngineRequest(operation=EngineOperation.EXECUTE, ipod_path=IP, plan=p, mapping=m, options=opts, device_info=ident, device_capabilities=ident.capabilities, progress_callback=lambda p: None, is_cancelled=lambda: False))
    print("sync:", str(getattr(r, "summary", r))[:600] if not callable(getattr(r, "summary", None)) else r.summary()[:600])
    if getattr(r, "errors", None) or getattr(r, "success", True) is False: stop(f"sync reported errors: {str(getattr(r, 'errors', None))[:800]}")

def set_fields(want):
    """Say outright what each track is, and fill the Podcasts menu. iOpenPod keeps whatever was stored before."""
    d = load_ipod_library(DB, merge_playcounts=False); T = d["mhlt"]
    if len(T) != want: stop(f"{len(T)} tracks after the sync, expected {want}")
    c = collections.Counter()
    for t in T:
        if str(t.get("Location", "")).lower().endswith(VIDEO):
            t.update(media_type=2, movie_flag=1, compilation_flag=0, remember_position=1, skip_when_shuffling=1); c["video"] += 1
        elif t.get("Genre") == "Podcast":
            t.update(media_type=4, compilation_flag=0, use_podcast_now_playing_flag=1, skip_when_shuffling=1, remember_position=1); c["podcast"] += 1
    for key in ("mhlp", "mhlp_podcast"):  # iOpenPod title-cases playlist names; put the real ones back
        for r in d.get(key) or []:
            if not r.get("master_flag"): r["Title"] = NAMES.get(norm(r.get("Title")), r.get("Title"))
    pl = []
    for key, ds in (("mhlp", 2), ("mhlp_podcast", 3), ("mhlp_smart", 5)):
        for r in d.get(key) or []:
            r = dict(r); r["_mhsd_dataset_type"] = ds; r["_mhsd_result_key"] = key; pl.append(r)
    q.write_cached_itunesdb(IP, tracks_data=T, playlists_data=pl)
    print("fields set:", dict(c), "of", len(T)); nano_dbversion.check(DB)

t0 = time.time(); ident = device(); print("iPod:", ident.model_family, ident.generation, "at", IP)
before = music(load_ipod_library(DB, merge_playcounts=False))
bk = backup(); gate(bk, "gate-before")
tracks, plan = make_plan(ident); print("plan:"); want = inspect(plan, tracks)
pickle.dump(plan, open(bk / "plan.pkl", "wb"))
if not a.go: print("\nPlan only. Nothing was written to the iPod. Add --go to sync."); sys.exit(0)
execute(plan, ident); nano_dbversion.check(DB); set_fields(want)
after = music(load_ipod_library(DB, merge_playcounts=False))
print(f"music: {len(before[0])} tracks in {len(before[1])} playlists before, {len(after[0])} in {len(after[1])} after,", "identical" if after == before else "DIFFERENT")
if a.replace:  # file name, length and size may change, but only for the tracks named with --replace
    for k, v in before[0].items():
        w = after[0].get(k)
        if v[0] in a.replace and w:
            print("replaced:", v[0], "| before", v[4:7], "| after", w[4:7])
            if v[:4] + v[7:] == w[:4] + w[7:]: before[0][k] = w
    print("everything else in the music:", "identical" if after == before else "DIFFERENT")
if after != before: stop(f"music changed; tracks that differ: {[v[0] for k, v in before[0].items() if after[0].get(k) != v][:10]}, playlists: {[k for k, v in before[1].items() if after[1].get(k) != v]}. The old database is in {bk}/iTunes")
ok = gate(bk, "gate-after")
_, again = make_plan(ident)
left = {k: len(getattr(again, k) or []) for k in ("to_add", "to_remove", "to_update_file", "playlists_to_add", "playlists_to_remove")}; print("second plan, should be all zero:", left)
print(f"took {time.time()-t0:.0f} s")
if not ok: stop(f"the gate failed, see {bk}/gate-after.txt. The old database is in {bk}/iTunes")
if any(left.values()): stop("a second sync would still change files")
print("GATE: PASS")
if a.eject: _orig(["sync"]); sys.exit(_orig(["diskutil", "eject", IP]).returncode)

#!/usr/bin/env python3
"""What works on this computer, and what is missing. Reads only, changes nothing.

  python3 tools/nano_doctor.py
"""
import glob, importlib.util, os, platform, shutil, subprocess, sys

MAC = platform.system() == "Darwin"
missing = []


def line(ok, what, fix="", need=True):
    print("  %-7s %s%s" % ("ok" if ok else ("MISSING" if need else "-"), what, "" if ok or not fix else "\n            " + fix))
    if need and not ok: missing.append(what)


def encoders():
    if not shutil.which("ffmpeg"): return ""
    return subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True).stdout


def ipods():
    """Mounted volumes that carry an iPod_Control folder. Only looks at the name, opens nothing."""
    where = ["/Volumes/*", "/media/*/*", "/run/media/*/*"]
    return [v for w in where for v in glob.glob(w) if os.path.isdir(os.path.join(v, "iPod_Control"))]


def main():
    enc = encoders(); pkg = "brew install ffmpeg" if MAC else "install ffmpeg with your package manager"
    print("To render videos")
    line(sys.version_info >= (3, 9), "Python %s" % platform.python_version(), "needs 3.9 or newer")
    line(importlib.util.find_spec("numpy") is not None, "numpy", "python3 -m pip install numpy")
    line(bool(enc), "ffmpeg", pkg)
    if enc:
        line(" libx264 " in enc, "ffmpeg can write H.264 (libx264)", "this build lacks it; " + pkg)
        line(" aac " in enc, "ffmpeg can write AAC", "this build lacks it; " + pkg)
    print("\nTo check files and sync (optional until you have an iPod plugged in)")
    line(shutil.which("ffprobe") is not None, "ffprobe", "comes with ffmpeg", need=False)
    line(shutil.which("fpcalc") is not None, "fpcalc, for iOpenPod's song matching", "brew install chromaprint" if MAC else "install chromaprint", need=False)
    line(any(shutil.which(c) for c in ("iopenpod", "iOpenPod")) or os.path.isdir("/Applications/iOpenPod.app") or importlib.util.find_spec("iopenpod") is not None,
         "iOpenPod", "https://iopenpod.com/ (it may be installed somewhere this script does not look)", need=False)
    line(shutil.which("say") is not None, "say, for spoken station IDs", "macOS only; record your own voice instead", need=False)
    found = ipods()
    line(bool(found), "iPod in disk mode" + (": " + ", ".join(found) if found else ""), "plug it in with a real 30-pin data cable; not needed to try the demo", need=False)
    print("\n" + ("Fix the MISSING lines above, then run this again." if missing else "Ready. Try:  python3 visualizers/nano_tv.py deck --demo"))
    sys.exit(1 if missing else 0)


if __name__ == "__main__": main()

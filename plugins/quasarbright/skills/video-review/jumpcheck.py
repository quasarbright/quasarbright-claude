#!/usr/bin/env python3
"""Find the frames in a render where something pops instead of easing.

Mike, 2026-12-03: "as a general principle let's try to avoid jumpy stuff in
animations". A pop is a change that happens in one frame while the frames
around it are calm or moving smoothly: a line that jumps from thick to thin,
a highlight that switches on, an object swapped for one at a different angle.
Looking at a few stills misses these, so this compares every frame with the
one before it.

For each frame it measures how much of the picture changed (the share of
pixels whose brightness moved by more than a threshold). A frame is flagged
when that share spikes well above its neighbors on both sides. Each flag is
labeled:

  cut     most of the picture changed: a scene cut, usually on purpose
  flash   the picture comes back to what it was within a few frames
  pop     a local change in one frame: the thing to look at

Usage:
  python3 jumpcheck.py render.mp4 [--out DIR] [--from S] [--to S]

With --out, it saves a before/after pair for each flag (DIR/<time>-<kind>.png)
so you can look at exactly what changed. Needs ffmpeg and numpy.
"""
import argparse
import json
import subprocess
import sys

import numpy as np

W = 320  # analysis width; small enough to be fast, big enough for a cut line


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate", "-of", "json", path],
        check=True, capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(num) / float(den)


def frames(path, start, end):
    w, h, fps = probe(path)
    hh = int(round(h * W / w / 2)) * 2
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", path]
    if end:
        cmd += ["-t", str(end - (start or 0))]
    cmd += ["-vf", f"scale={W}:{hh}", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, hh, W).astype(np.int16)
    return arr, fps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out")
    ap.add_argument("--from", dest="start", type=float, default=0)
    ap.add_argument("--to", dest="end", type=float)
    ap.add_argument("--level", type=int, default=24, help="brightness change that counts (0-255)")
    ap.add_argument("--ratio", type=float, default=4.0, help="how far above its neighbors a spike must be")
    ap.add_argument("--floor", type=float, default=0.002, help="smallest changed share worth flagging")
    a = ap.parse_args()

    f, fps = frames(a.video, a.start, a.end)
    if len(f) < 3:
        sys.exit("too few frames")
    changed = np.concatenate([[0.0], (np.abs(np.diff(f, axis=0)) > a.level).mean(axis=(1, 2))])
    flags = []
    for t in range(1, len(f)):
        c = changed[t]
        if c < a.floor:
            continue
        around = np.concatenate([changed[max(1, t - 8):t], changed[t + 1:t + 9]])
        calm = np.median(around) if len(around) else 0.0
        before = changed[t - 1]
        after = changed[t + 1] if t + 1 < len(f) else 0.0
        if c < a.ratio * max(calm, a.floor / a.ratio) or before > c / 2 or after > c / 2:
            continue
        # back to how it was within 6 frames: a flash (a gag, or a stray frame)
        back = any((np.abs(f[k] - f[t - 1]) > a.level).mean() < c / 4
                   for k in range(t + 1, min(len(f), t + 7)))
        kind = "cut" if c > 0.3 else "flash" if back else "pop"
        flags.append((a.start + t / fps, kind, c, t))

    for time, kind, c, t in flags:
        print(f"{time:8.2f}s  {kind:5s}  {100 * c:5.1f}% of the picture changed in one frame")
    if not flags:
        print("no jumps found")

    if a.out and flags:
        import os
        os.makedirs(a.out, exist_ok=True)
        for time, kind, c, t in flags:
            pair = np.concatenate([f[t - 1], np.full((f.shape[1], 4), 255, np.int16), f[t]], axis=1)
            name = f"{a.out}/{time:07.2f}-{kind}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                            "-s", f"{pair.shape[1]}x{pair.shape[0]}", "-i", "-", name],
                           input=pair.astype(np.uint8).tobytes(), check=True)
        print(f"before/after pairs in {a.out}")


if __name__ == "__main__":
    main()

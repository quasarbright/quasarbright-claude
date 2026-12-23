#!/usr/bin/env python3
"""Cut the bass, match the loudness and check a short sound effect before anyone hears it.

  python3 -I prep.py out.mp3 in.mp3 [--ref approved.wav] [--from 0.1] [--to 0.4] [--hp 180]
  python3 -I prep.py --check file.mp3 ... [--ref approved.wav]
  python3 -I prep.py --test

Loudness is the loudest 50 ms after the high-pass, compared with --ref (a sound Mike already likes), or a
fixed level without one. Everything is measured again on the finished file, after the mp3 step. Exits 1 when a
file fails: over 15% of its energy below 250 Hz (rumble), or a peak over 0.8 (clips when sounds overlap).
Needs numpy and ffmpeg.
"""
import argparse, os, subprocess, sys, tempfile
import numpy as np

RATE, MAX_LOW, MAX_PEAK = 44100, 0.15, 0.8


def read(path, filters=""):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE)] + (["-af", filters] if filters else []) + ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-"] + (["-b:a", "192k"] if path.endswith(".mp3") else []) + [path], input=pcm, check=True)


def low_share(x):
    power, freq = np.abs(np.fft.rfft(x)) ** 2, np.fft.rfftfreq(len(x), 1 / RATE)
    return float(power[freq < 250].sum() / max(power.sum(), 1e-12))


def loudness(x):
    n = int(0.05 * RATE)
    x = np.pad(x, (0, max(0, n - len(x) + 1)))
    total = np.cumsum(np.r_[0, x.astype(np.float64) ** 2])
    return float(np.sqrt((total[n:] - total[:-n]).max() / n))


def check(path, ref):
    x = read(path)
    low, peak, loud = low_share(x), float(np.abs(x).max()), loudness(x) / ref
    bad = [w for w, b in ((f"{low:.0%} of it is bass", low > MAX_LOW), (f"peaks at {peak:.2f}", peak > MAX_PEAK)) if b]
    print(f"{'BAD ' if bad else 'ok  '} {os.path.basename(path)}: {len(x) / RATE:.2f}s, bass {low:.0%}, peak {peak:.2f}, {loud:.2f}x the reference's loudness" + (": " + ", ".join(bad) if bad else ""))
    return not bad


def prep(out, src, ref, start, end, hp):
    x = read(src, f"highpass=f={hp},highpass=f={hp}")
    n = RATE // 100
    env = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x) - n, n)])
    on = np.nonzero(env > env.max() * 0.08)[0]
    a = max(0, on[0] * n - RATE // 200) if start is None else int(start * RATE)
    b = (on[-1] + 3) * n if end is None else int(end * RATE)
    y = x[a:b]
    fade_in, fade_out = min(RATE * 3 // 1000, len(y) // 4), min(RATE // 20, len(y) // 3)
    y[:fade_in] *= np.linspace(0, 1, fade_in)
    y[-fade_out:] *= np.linspace(1, 0, fade_out)
    write(out, y * min(ref / loudness(y), 0.7 / np.abs(y).max()))
    return check(out, ref)


def test():
    t = np.arange(RATE // 2) / RATE
    click = np.sin(2 * np.pi * 2000 * t) * np.exp(-t * 30)
    boom = 0.3 * click + np.sin(2 * np.pi * 60 * t) * np.exp(-t * 3)  # a clack with a hum under it
    with tempfile.TemporaryDirectory() as d:
        raw, out = os.path.join(d, "boom.wav"), os.path.join(d, "out.mp3")
        write(raw, boom / np.abs(boom).max() * 0.95)
        assert not check(raw, 0.2), "a booming, near-clipping sound must fail"
        assert prep(out, raw, 0.2, None, None, 180), "the same sound with its bass cut must pass"
    print("tests pass")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*"); p.add_argument("--check", action="store_true"); p.add_argument("--test", action="store_true")
    p.add_argument("--ref"); p.add_argument("--from", dest="start", type=float); p.add_argument("--to", dest="end", type=float); p.add_argument("--hp", type=int, default=180)
    o = p.parse_args()
    if o.test:
        test(); sys.exit()
    ref = loudness(read(o.ref)) if o.ref else 0.25
    if o.check:
        sys.exit(0 if all([check(f, ref) for f in o.files]) else 1)
    if len(o.files) != 2:
        p.error("give the output file, then the input file")
    sys.exit(0 if prep(o.files[0], o.files[1], ref, o.start, o.end, o.hp) else 1)

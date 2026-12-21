"""Generate one sound effect with OpenRouter's speech endpoint (Seed Audio 1.5) and log its cost.

  python3 sound.py OUT.mp3 "[a door creaks open] no speech, no music"
  python3 sound.py --spend

Needs OPENROUTER_IMAGE_API_KEY (the shared "claude-image-gen" key). Every call appends a line to
costs.jsonl next to the output file. Keep at most 2-3 calls in flight. Untested (see SKILL.md).
"""
import json, os, sys, time, urllib.error, urllib.request

API = "https://openrouter.ai/api/v1"
MODEL = "bytedance-seed/seed-audio-1-5"


def _key():
    k = os.environ.get("OPENROUTER_IMAGE_API_KEY")
    if not k:
        sys.exit("OPENROUTER_IMAGE_API_KEY is not set in this session.")
    return k


def _get(path):
    req = urllib.request.Request(f"{API}{path}", headers={"Authorization": "Bearer " + _key()})
    return json.load(urllib.request.urlopen(req, timeout=60))["data"]


def cost_of(gen_id, tries=6):
    """Cost of one generation; the stats lag a few seconds after the call."""
    for _ in range(tries):
        try:
            return _get(f"/generation?id={gen_id}").get("total_cost")
        except urllib.error.HTTPError:
            time.sleep(5)
    return None


def sound(out, prompt, model=MODEL, fmt=None, retries=4):
    """Writes the audio to `out` and returns its cost in dollars (None if unknown), or False on failure."""
    fmt = fmt or ("pcm" if out.lower().endswith(".pcm") else "mp3")
    body = {"model": model, "input": prompt, "response_format": fmt, "provider": {"only": ["seed"]}}
    req = urllib.request.Request(f"{API}/audio/speech", data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + _key(), "Content-Type": "application/json"})
    t = time.time()
    for attempt in range(retries + 1):
        try:
            r = urllib.request.urlopen(req, timeout=300)
            break
        except urllib.error.HTTPError as e:
            msg = e.read()[:800].decode(errors="replace")
            if e.code == 429 and attempt < retries:
                time.sleep(30)
                continue
            print(out, "ERROR", e.code, msg, file=sys.stderr)
            return False
    data, gen_id = r.read(), r.headers.get("X-Generation-Id")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "wb").write(data)
    cost = cost_of(gen_id) if gen_id else None
    rec = {"file": out, "model": model, "bytes": len(data), "generation_id": gen_id, "cost": cost,
           "secs": round(time.time() - t, 1), "prompt": prompt}
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), "costs.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps({k: rec[k] for k in ("file", "cost", "secs")}))
    return cost


def spend():
    d = _get("/key")
    return {k: d.get(k) for k in ("usage", "usage_monthly", "limit", "limit_remaining", "limit_reset")}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?")
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--spend", action="store_true")
    a = ap.parse_args()
    if a.spend:
        print(json.dumps(spend(), indent=1))
    elif a.out and a.prompt:
        sys.exit(0 if sound(a.out, a.prompt, a.model) is not False else 1)
    else:
        ap.print_help()

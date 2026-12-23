---
name: sound-gen
description: Generate a sound effect (door creak, whoosh, impact, ambience) for one of Mike's (quasarbright) projects or videos with a text-to-audio model on OpenRouter (ByteDance Seed Audio 1.5) - the API, key, cost, prompting and trimming. Use when a hand-made sound has been rejected twice (steering/rules/sound-handmade-first.md), or when Mike asks for a generated sound.
---

# Sound generation

Sound effects start hand-made (`../../steering/rules/sound-handmade-first.md`). Use this skill after
Mike has rejected two hand-made rounds of the same sound, or when he asks for a generated one.

**Tested 2026-12-21** (six door sounds for a puzzle game): it works with the shared key. Each call
took about 19 seconds and cost 0.001 to 0.006 USD (it bills the length it returns, which can run
longer than asked: 0.26 to 1.8 seconds for "very short" prompts). Trim it yourself: cut around
the loudest transient rather than just stripping leading silence, since the hit can sit late.
Generated effects tend to come out noisy and scrape-y; for short, quick game sounds that must match
each other, synthesizing one kit in code may fit better. Bracketed prompts with "no speech, no music, no background" gave no speech in all six
(checked by spectrogram).

## The API

- Model: **`bytedance-seed/seed-audio-1-5`**. It makes speech, sound effects and music from one
  text prompt, up to six minutes, MP3 or PCM. Listed at 0.15 USD per minute of output, billed by
  the second; in practice a half-second effect cost about 0.001 USD.
- `POST https://openrouter.ai/api/v1/audio/speech`, header `Authorization: Bearer $OPENROUTER_IMAGE_API_KEY`.
  Body: `model`, `input` (the prompt), `response_format` (`"mp3"` or `"pcm"`, 16-bit LE),
  `provider: {only: ["seed"]}`. `voice` is optional; leave it out for a pure effect.
  A 200 is raw audio bytes; an error is JSON, so check the status before saving. The response
  carries no cost: look it up with `GET /api/v1/generation?id=<X-Generation-Id header>`.
- The key is the same `claude-image-gen` key the `image-gen` skill uses (10 USD a month, shared
  with images). If it's missing, say so; don't look for another key.
- `sound.py` next to this file makes one call, saves the file and logs the cost to `costs.jsonl`
  beside it: `python3 -I sound.py out.mp3 "prompt"`. `python3 sound.py --spend` shows the key's usage.

## Prompts

The model also speaks, so a bare noun can come back as someone saying it. Describe only the sound,
in brackets, and say there's no voice and no music:
`[a heavy wooden door creaks open slowly, then thuds shut] no speech, no music, no background`.
Say how long it should be and what it should sound like it's made of (wood, metal, cloth), and
whether it's close or far. Make two or three variants (at most 2 or 3 requests in flight). You can't listen to them, so
judge by measurement (below) and let Mike pick.

## Before showing it

**Run `prep.py` on every sound first, and send nothing it marks BAD.** Mike rejected most of a batch as
"bass earblast": the files were matched on overall loudness, so the ones that were mostly low rumble got
boosted until the rumble boomed.

- `python3 -I prep.py out.mp3 raw.mp3 --ref <a sound he already likes>` cuts the lows, trims, fades, matches
  loudness to the reference, then measures the finished mp3: at most 15% of its energy below 250 Hz, peak
  at most 0.8. Pass `--from` and `--to` in seconds to pick the part, and raise `--hp` when it's still BAD.
- `python3 -I prep.py --check <files>` measures without changing anything, and `--test` runs its own test.
- Don't add overtones or distortion to make a hum audible on a phone; it makes the boom worse. Ask for a
  thinner sound instead ("thin and light, no bass" in the prompt works).
- Look at the loudness over time as well. One prompt can return two hits, or a click before the part you
  want: cut to one hit, or split them (a press and a release).
- In a game or page, render the sounds that can land together, all at once, through the real output chain
  (an OfflineAudioContext) and check that the peak stays under 1.

Claude can't hear, so check what can be measured: trim leading and trailing silence (about -50 dBFS; pydub isn't installed in cloud sessions, so use ffmpeg's
`silenceremove`, `areverse` to trim the tail the same way, `volume` and `afade`), fade the ends a few milliseconds so there's no click, match loudness to the project's
other sounds, and check the length. Look at a waveform or spectrogram for speech-like structure
(a formant ladder, syllable rhythm) and reject those. Then show it in place: in the real project
or video, at its real moment, not as a loose file. For a web page, ship the variants as files,
fetch and decode them into WebAudio buffers (decode again for each new AudioContext), pick one
with a URL parameter so Mike can try each at its moment, and list them on a soundboard page. Send each variant as its own file with a
one-line caption. Record his verdict in the taste store (the `persona` skill, Squidward / Soundman).

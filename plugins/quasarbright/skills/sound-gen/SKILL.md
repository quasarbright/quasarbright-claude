---
name: sound-gen
description: Generate a sound effect (door creak, whoosh, impact, ambience) for one of Mike's (quasarbright) projects or videos with a text-to-audio model on OpenRouter (ByteDance Seed Audio 1.5) - the API, key, cost, prompting and trimming. Use when a hand-made sound has been rejected twice (steering/rules/sound-handmade-first.md), or when Mike asks for a generated sound.
---

# Sound generation

Sound effects start hand-made (`../../steering/rules/sound-handmade-first.md`). Use this skill after
Mike has rejected two hand-made rounds of the same sound, or when he asks for a generated one.

**Untested as of 2026-12-21.** The session that wrote this couldn't reach openrouter.ai and had no
key. The first session to use it: run one short effect, confirm it has no speech or music, note
the real cost, and fix this section (and anything below that turned out wrong) with
`quasarbright:update-plugin`.

## The API

- Model: **`bytedance-seed/seed-audio-1-5`**. It makes speech, sound effects and music from one
  text prompt, up to six minutes, MP3 or PCM. Listed at 0.15 USD per minute of output, billed by
  the second, so a 2-second effect is about 0.005 USD.
- `POST https://openrouter.ai/api/v1/audio/speech`, header `Authorization: Bearer $OPENROUTER_IMAGE_API_KEY`.
  Body: `model`, `input` (the prompt), `response_format` (`"mp3"` or `"pcm"`, 16-bit LE),
  `provider: {only: ["seed"]}`. `voice` is optional; leave it out for a pure effect.
  A 200 is raw audio bytes; an error is JSON, so check the status before saving. The response
  carries no cost: look it up with `GET /api/v1/generation?id=<X-Generation-Id header>`.
- The key is the same `claude-image-gen` key the `image-gen` skill uses (10 USD a month, shared
  with images). If it's missing, say so; don't look for another key.
- `sound.py` next to this file makes one call, saves the file and logs the cost to `costs.jsonl`
  beside it: `python3 sound.py out.mp3 "prompt"`. `python3 sound.py --spend` shows the key's usage.

## Prompts

The model also speaks, so a bare noun can come back as someone saying it. Describe only the sound,
in brackets, and say there's no voice and no music:
`[a heavy wooden door creaks open slowly, then thuds shut] no speech, no music, no background`.
Say how long it should be and what it should sound like it's made of (wood, metal, cloth), and
whether it's close or far. Make two or three variants (at most 2 or 3 requests in flight). You can't listen to them, so
judge by measurement (below) and let Mike pick.

## Before showing it

Claude can't hear, so check what can be measured: trim leading and trailing silence (pydub, about
-50 dBFS), fade the ends a few milliseconds so there's no click, match loudness to the project's
other sounds, and check the length. Look at a waveform or spectrogram for speech-like structure
(a formant ladder, syllable rhythm) and reject those. Then show it in place: in the real project
or video, at its real moment, not as a loose file. Send each variant as its own file with a
one-line caption. Record his verdict in the taste store (the `persona` skill, Squidward / Soundman).

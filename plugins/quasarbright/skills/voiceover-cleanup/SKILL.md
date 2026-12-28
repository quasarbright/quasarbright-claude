---
name: voiceover-cleanup
description: Clean Mike's (quasarbright) raw voiceover take automatically, the way he does it by hand in Audacity - keep the last good read of each line, obey spoken notes in the take ("use the first take"), noise-gate, spectrally delete leftover breaths and mouth clicks, fix plosives - and hand back a cleaned file, Audacity label tracks and a report. Use whenever Mike has recorded a voiceover and wants it edited or cleaned up.
---

# Cleaning a raw voiceover take

Mike records a whole script in one take. He re-reads any line he fumbles, and sometimes talks to
the editor in between ("let me redo that", "actually use the first take, that one was better").
By hand he then cut the retakes, ran Audacity's Noise Gate, spectrally deleted the breaths and
mouth clicks the gate let through, and pulled the lows off plosives. This skill does all of it and
leaves him a report to skim instead of an hour in a spectrogram.

This is Soundman's work (the `persona` skill's Names table): read `guides/soundman` in the
store first, and before handing a clean on, have a fresh Soundman subagent listen to every splice
(`video-review`, "Soundman owns the audio"). Restarts mean the later take wins, and no splice may
clip a word's start or end, including an "s" after a stop consonant's silent closure.

The tool is `narration/cleanup.py` in the manim-videos repo. Its module docstring has the
measurements behind every default; read it before changing a number.

## Where it runs

On Mike's Mac. Whisper weights and the raw takes live there, and the repo's venv has
`mlx_whisper`. From a cloud thread use Remote Control in `~/GitHub/manim-videos`. Raw takes from
past videos are Audacity projects in OneDrive/Videos/<video>/<name>.aup3; the tracks are named
raw, cut, dry, wet, and wet (or the last row) is the final. A cloud session can read the audio
out of an .aup3 without Audacity: it is SQLite, see `sampleblocks` and the binary XML in
`project.doc`.

## Steps

1. **Run it.** `.venv/bin/python -m narration.cleanup <take> --script <video>/script.py`. The
   script can also be his Obsidian note (`.md`: code blocks, `>` notes and headings are skipped)
   or plain text. The first run transcribes the take verbatim, with false starts kept, into
   `<take>.whisper-small-verbatim.json` next to it, and reuses that file after.
2. **List his spoken notes, every take, before anything else.** Mike talks to the editor while he
   records: take choices ("use the first take"), wording changes he makes as he reads ("I'm going to
   reword number 88", then the new wording), visual ideas ("when I say 4D, show a rotating
   hypercube"), memes, asides. Run `.venv/bin/python -m narration.notes <take> --script
   <video>/script.py --transcript <whole-take words> --transcript <40 s windows words> --out
   <video>/voice/spoken-notes.md`: it lists every off-script phrase of 3 or more words or with a cue
   word, from every Whisper run (each run drops different words). Read the transcript around each
   one, then:
   - post the whole list to Mike in plain words, grouped (take choices, wording changes, visual
     notes, asides), right away;
   - send every wording change and visual note to whoever owns the script and animation, so the
     script (script.md, script.py and any reading copy) matches what he said;
   - answer every line in the notes file after its dash ("obeyed: kept take 1", "script changed:
     ...", "cut: retake chatter") and fill in `sent:` with where you posted the list. Commit it.
   **Speech no Whisper run heard.** A note only shows up if some run wrote its words down, so
   `narration.notes` (given the take's path) also adds an `[unheard]` line for every stretch that
   is voiced (above -42 dBFS) with no word from any run over it. Listen to each (or re-transcribe it
   alone, boosted, with no prompt) and answer it like a note; the master build needs those answered
   too. If Mike says he said something and no run has it, make a third transcription of the whole
   take with no prompt before telling him it isn't there, and ask whether he said it while not
   recording or in a message instead. (2026-12-08: Mike remembered a footnote note in the final
   take; three runs and this check agreed it wasn't in the file.)
   **Wording too.** Mike changes words as he reads and expects the script to follow, announced or
   not. Once the edit list exists, run `narration.notes` again with `--spans <spans.json>`: it adds a
   `[wording]` line for every place the master's words differ from the script (heard by both
   Whisper runs, or any two of three). A `[slip?]` line is a meaning word of the script he didn't
   say ("corner" read for "center", a clause dropped): quote both versions to Mike and ask "slip
   to re-record, or keep what you said?"; only his answer, written "Mike: ...", clears it.
   Mishearings of names, numbers in digits and contractions aren't flagged. (2026-12-08: a
   "corner"/"center" swap was answered "script changed" by us and reached the video: "That's
   something that you should have caught.") Patch takes he records later go after the main take
   in one combined take (2 s apart), tone-matched to the main take by long-term spectrum against
   his earlier read of the same words, so one edit list covers them. Otherwise answer each "script changed" (after the script owner updates script.md,
   script.py and the reading copy) or "slip". (2026-12-08: only his announced edits from the
   12-06 take reached the script, so he read the old wording again for the final take.)
   `narration.master --notes <file>` refuses to build until every note found in the take has an
   answered line and `sent:` is filled in; the accept file can't wave this through. (2026-12-08:
   the notes in the throwaway take were never listed back to him: "make sure my spoken notes get
   back to you and update the script ... also prevent this from recurring".) The report also opens
   with a "Spoken notes" section.
3. **Read `<take>.cleanup/report.md`, all of it.** That is where your judgment goes:
   - **Everything cut** lists the earlier takes, false starts and anything said off script. Look
     for directions to the editor. "Use the first take", "that one was better" and "keep that" all
     name a take; "cut that" or "redo that" confirm the default. Also look for ad-libs worth
     keeping, and say so in your summary rather than deciding for him.
   - **Retakes** lists each block read more than once, numbered in recording order, with the kept
     take marked. By default the last read is kept; every cut Mike has made follows that rule.
   - **Off script but kept** are words glued to a kept line because they were said in the same
     breath. Check that none of them is a note to the editor.
   - **Script words never heard** are usually Whisper's misses, and their audio stays. A whole
     line missing means he didn't record it. Tell him which line.
4. **Obey the directions.** Put the take number for each block he asked about in
   `<take>.cleanup/choices.json`, then run again with `--choose <take>.cleanup/choices.json`. If a
   direction can't be expressed as a take choice, do the edit in code or tell him.
5. **Check every splice before anyone hears it.** Read "Splices moved" and "Words lost at
   splices" in the report (the clean is re-transcribed by default; `--no-verify` skips it). Every
   line marked "listen" is an edge still in sound: judge it against the raw before sending, and
   check each lost word in the raw and the clean. A hand edit (your own list of spans instead of
   the take picker) goes through the same `settle_spans` and `lost_words` calls: never splice by
   Whisper's word times alone. They are often 0.2 s off, so a cut at "the quietest point before
   the next word" can land in a "t" closure inside the word or keep a breath (Mike, 2026-12-06:
   "sledgehammer clean literally starts with a breath", "3D spliced clean literally loses words").
6. **Spot-check the fixes.** `labels-clean.txt` marks every deleted click or breath and every thump
   fix on the cleaned file, and `labels-raw.txt` marks every keep and cut on the raw take.
   He imports them in Audacity (File > Import > Labels). Before calling the clean finished, listen
   to a few plosive fixes on the real recording: plosives only show up on a real voice, never in
   the draft.
7. **Report to him.** Every listening test sends three clips of the same spot: his raw, his own edit
   when there is one, and yours (Mike, 2026-11-26: "you should include the raw for comparison").
   Then say in a few lines what you obeyed, any ad-lib you cut that he might want
   back, any line that was never recorded, and the counts of fixes. Attach `clean.wav` or a short
   excerpt, not the whole report.
8. **Build the shipped master with `narration.master`, from a committed edit list.** Once the
   takes are picked (or for any hand edit), write the edit as `[[raw_start, raw_end, label], ...]`
   in playing order (an optional 4th item `{"fade_out": 0.035}` eases out an end cut mid-phrase)
   and commit it with the video, so any machine rebuilds the master from the take:
   `.venv/bin/python -m narration.master <take> <spans.json> <out.flac> --script <video>/script.py
   --transcript <whole-take words> --transcript <40 s windows words> --accept <accept.txt> --notes <video>/voice/spoken-notes.md`.
   It refuses to build on: a span that runs backwards, is under 0.1 s or replays raw audio; a
   master not exactly as long as its spans; an edge on sound or inside a word (a gap shorter than a
   pause, like the "p" closure before the "s" of "shapes"), measured on the raw take; script words
   no Whisper run heard; restarts or false starts set off by a pause; and a breath-like sound still
   in a pause after cleaning (`pause_leftovers`). Give it two Whisper runs
   (`transcribe_windows` and the whole take): each run hallucinates somewhere different (a windowed
   run once heard "Okay, now back to number 89" over 13 s of a script line). A flag a person has
   listened to goes in the accept file, one line each, with the reason. Never ship `--draft`.
   (2026-12-07: an edit built by hand ran one span backwards and silently lost 15.6 s of narration.)
9. **Fresh ears before anyone hears it.** A subagent with none of your reasoning gets the raw take,
   the master, the edit list, the script and the transcripts, and checks every join: Whisper on a
   short master clip across it (6-12 s; long clips hallucinate) and on the raw that was cut away,
   levels and the 4-12 kHz band either side, plus a coverage pass of the whole master. Brief it with
   Mike's rules (said, stopped, said again is a retake: keep only the later take; no clipped word
   starts or ends; no clicks, breaths or half syllables at joins, and none at speech starts or
   between sentences either). It checks the pauses as well as the joins: every region the
   cleanup changed (diff the master against a build without the pause passes) for lost sound at
   word edges, and a sweep for breaths and clicks still left at speech starts and between
   sentences. (2026-12-08: the review only looked at joins, so breaths inside kept spans and a lip
   smack opening a title card reached Mike: "are you even cleaning?") Fix its must-fixes, rebuild,
   and only then send anything.
10. **Hand it on.** The master is what `narrated-video`'s `MasterRecordingService` aligns to.
   Mastering (loudness) happens later, on the finished render.

## What it does, and the defaults

| Step | Default | Why |
|---|---|---|
| Takes | last full read of each line; jumps of more than about 300 script words cost much more | every retake cut he made kept the last read; a common phrase repeated in a recap shouldn't look like a retake |
| Splices | butt splice at the quietest point of the pause, keeping up to 0.25 s lead-in and 0.3 s tail, 3 ms fades | his splices are butt splices; the fades stop a join from clicking |
| Splice edges | each edge settles into real silence (within 5 dB of the room's floor for 40 ms); an edge in sound moves outward up to 0.8 s, but a start never moves back over a whole word that isn't kept; then an unvoiced breath (80 ms or more, energy under 4 kHz) set off from the word by silence is cut off | Whisper's word times can't say where a word ends. Red-green tests: `narration/testdata/` (the sledgehammer breath and "self-intersection") |
| Lost words | the clean is re-transcribed and every kept raw word must be heard where the splice put it (a word missing its last syllable counts as lost) | a clipped word is what a viewer hears first |
| Noise Gate | threshold −40 dBFS (peak), reduction −35 dB, attack 10 ms, hold 50 ms, decay 100 ms | fitted to his polynomials wet track: 0.2 dB mean error per 10 ms frame, 0.5 dB on frames it turns down. This is his expander step and takes out the faint breaths between phrases |
| Clicks and breaths before a word | deleted (60 dB down, whole spectrum) when a burst of 30 ms or less over −65 dBFS sits alone in a pause, within 0.35 s before the word | the thin vertical strips left of a word; he deleted 11 in polynomials after the gate, this finds 7 plus 1 he left in. He never managed to fix clicks inside words by hand; the next two rows do |
| Clicks inside speech | over 2 kHz capped at the voice's own level around the strip, where 10 to 18 kHz jumps 15 dB over its 60 ms median for 40 ms or less while the voice carries on around it | the tall thin strips over a vowel; about 19 a minute on the macros raw, 2 on clean polynomials. A "t" or "k" has silence before it and is left alone |
| Faint clicks inside speech | the same cap, where 8 to 14 kHz on a 1 ms envelope (read every 0.25 ms) jumps 18 dB, lasts 4 ms or less, beats every other spike within 13 ms by 6 dB, and voice carries on around it | ticks too quiet for 5 ms blocks, hidden between the glottal pulses. The "the bits" click at 105.93 s on the macros raw; about 12 a minute there, 1 on polynomials |
| Pauses | every pause between words (Whisper gap of 0.15 s or more, or a punctuation mark) is emptied, 60 dB down with 30 ms fades, between the real word edges found in the audio: a laxly tracked pitch, words carried on through any sound over −40 dBFS or an "s" over −45 dBFS across dips up to 0.15 s, 0.10 s kept after a word and 0.12 s before one (an "f", "h" or "th" comes before the voice). A pause with 3 pitched frames in a row (a word Whisper missed) is left alone and reported | before 2026-12-08 breaths were only cut at splice edges, and every breath inside a kept span reached Mike. A first version with a strict pitch tracker and fixed tails ate "shapes", "respect", final and initial "s"; those spots are tests now. A breath joined straight onto a word with no dip stays: cutting it risks the word |
| Lone noises | any sound with 30 ms of real silence (−60 dBFS) on both sides, no 3-frame run of voice or loud "s", and not within 0.2 s after speech (a stop's release), deleted | dry-mouth clicks between words, wherever Whisper's times say they are |
| Plosives | lows under 150 Hz cut by their excess (up to 30 dB) where they jump 15 dB over the 200 Hz to 1 kHz band at −45 dBFS or louder, for the pop only | never a high-pass on the whole take: Mike found his own macros low cut took too much. Fires 0 times on the MV7+ polynomials take, about 14 a minute on macros |
| Thumps | under 60 Hz down 25 dB where the sub-40 Hz band jumps 15 dB over its 200 ms median, above −60 dBFS | all of his "plosive" fixes in polynomials were this; finds 7 of 8, and a false hit can't touch the voice |
| High-pass | off (`--highpass 80` to turn on) | the plosive fix is targeted instead. Mike thinks the MV7+ 75 Hz filter is on but isn't sure: ask him the next time a vocal take comes in |

`--no-cut` skips take picking and only gates and repairs, for a file that is already edited.

## Known gaps

Mike approved the results on 2026-11-26 ("you did better than me on some"), with these open:

- **Faint clicks right at a word onset.** He still hears one on "the bits" (macros raw, about
  105.9 s) after the faint-click pass. A click that lands on the first glottal pulse of a word is
  not separated from the voice by either click detector.
- **A breath joined straight onto a word stays.** Breaths in pauses and lone noises are cut
  (`pause_noises`, `lone_noises`), but one that runs on from a word with no dip in level can't be
  told from the word's own end safely. About one a minute on the CRC take, mostly −38 to −52 dBFS.

Tell him about these when you hand over a clean, and fix them the way "Changing it" says.

## Changing it

Measure against his hand edit before showing him anything: run it on a project with raw and wet
tracks and compare the clean with wet in aligned 10 ms frames. Anything done in blocks must use the
real block length (220 samples at 44.1 kHz, not 220.5): the first version drifted 0.34 s by minute
2.5, gated out words, and the samples he heard were "terrible".

When Mike corrects the result ("you cut a good take", "that breath is still there"), find the
case in the report and labels, fix the rule in `cleanup.py`, add a test to
`narration/test_cleanup.py`, and say in the docstring which recording taught it. To re-calibrate
against a new hand-edited project, compare its tracks sample by sample: the cut track is exact
copies of raw spans, so matching 32-sample hashes recovers every splice, and the wet track lines
up with the cut track by cross-correlation of 0.5 s chunks.

## Loudness, before any master leaves you

A master from `narration.master` is cleaned, not mastered: the CRC one sat at -25 LUFS and Mike
heard the render as "very quiet" (2026-12-09). Before handing a master on, run
`python -m narration.loudness master.flac mastered.flac`: gain to -16 LUFS integrated and a
lookahead limiter for the peaks (true peak at most -1 dBTP), nothing else. It exits 1 when the result
lost more than 30% of the take's speech dynamics or changed its tone above 8 kHz.

The goal is the cleaned take with the volume turned up. A gate or expander, fast compression and
a de-esser all failed that: the first CRC boost (gate, 3.5:1 at 4/70 ms, +20 dB) cut the level spread
to a third and lifted hiss and breaths, and Mike said "the audio quality went to shit ... when i
listen to the original recording and turn my computer volume up it sounds fine". The audio-doc
compressor (3:1, 10/100 ms) still pumped syllable by syllable. Don't push past -16 to reach
YouTube's -14: Mike's loud phrase openings sit 10 to 15 dB over his median speech, so every extra dB
means heavy limiting, and YouTube never turns quiet uploads up anyway. Tell the video side to apply
no extra gain or processing to the voice and to check that the mix lands near the master's level.

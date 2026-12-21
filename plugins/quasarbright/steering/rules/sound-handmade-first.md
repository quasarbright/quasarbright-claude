# Sound effects: hand-made first, a sound model after two misses

Sound effects in Mike's projects and videos (a door creak, a click, a whoosh) start hand-made:
synthesized in code (Web Audio, pydub, numpy) or cut from audio already in the project. Same as
art (`art-svg-first.md`), so they can change as fast as the design does.

But Claude can't hear, so a hand-made sound has no quality floor (one door sound took six rounds).
When Mike has rejected two hand-made rounds of the same sound, don't make a third: generate it with
the `quasarbright:sound-gen` skill (a text-to-audio model on OpenRouter, about half a cent a short
effect), trim it, and show that. He can also ask for the model directly. Keep the hand-made
version next to it.

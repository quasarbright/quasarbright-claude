---
name: make-game
description: How to work on any of Mike's (quasarbright) games, puzzle or not - the order of work, keeping a list of tricks, building and proving levels, gyms and galleries, sound boards, rule tests, balance checks, blind playtests and the ideas list. Use when starting a game, or when adding or changing a mechanic, level, enemy, item, sound or effect in one.
---

# Working on a game

This is how to work. What makes a game good to Mike is in the live taste store, domain `game-design`.
Read those lessons first (the `persona` skill, "Reading it"). Mark, the game designer persona,
holds proposals to them.

Everything here applies to every game unless it says **puzzle games**. Set up each tool when the
game first needs it. A one-evening toy may only need the ideas list and a playtest.

A game that calls a language model while you play also needs the `llm-game` skill.

**Two words Mike uses.** A *mechanic* is something you have to implement. A *trick* is a consequence
of the mechanics that a player discovers.

## Order of work

1. **Mechanics before art and polish,** with enough of both that they don't get in the way of
   judging the mechanics.
2. **Build it instead of pitching it.** An idea for a level or mechanic goes into the game, gets a
   blind playtest, and reaches Mike as something to play. Written pitches are hard to judge.
3. **Before adding a mechanic,** look for a trick the existing ones already allow, and check that
   waiting or repeating one move doesn't beat it.
4. **Test two rules against each other by building both,** next to each other, and playing them.
5. **Prove the smallest loop is fun before building around it.** One round first, then money,
   progression or scale. Try a new loop on a level that already exists before making anything new.
6. **A big restyle starts as a clickable mock** with a short tour of every screen, so Mike can give
   all their notes at once. Playtest again after it's built: once a game looks finished, rough rules
   read as bugs.

## The ideas list

Keep one file in the repo (`TODO.md`, or `docs/ideas.md` when it grows) with every idea in a line or
two, under Now, Next, Maybe and Dropped. Dropped ideas keep a one-line reason so nobody pitches them
again. "Write it down" and "P1" mean this list, not a build. Mike wants a list like this for every
project, not only games.

A game that keeps growing also gets a **decision log** (`docs/decisions.md`): a numbered entry per
real decision, with the question, the options, what Mike picked in their words, why, and the
evidence. Never rewrite an old entry; the new one says which it replaces. Check it before proposing
something, since it may have been tried.

## Tricks

- **Keep a list of tricks,** in Mike's names where they named them, with the level or situation that
  teaches each one. Add to it the day a trick turns up.
- **Look for tricks all the time:** in intended solutions, in playtesters' odd solutions, in bugs,
  and in things that happen by accident while playing and not solving anything. When Mike says "huh,
  that's interesting" about something in play, it's probably a trick.
- **A new trick gets a level that forces it,** maybe a few variants, and later a level that combines
  it with others. Now and then, read the list for tricks no level uses and pairs never combined.
- **Puzzle games: make the list data that a test reads.** Each level names the tricks its solution
  needs, mechanics are read from its map, and each trick or mechanic names the level that teaches
  it. The test fails when a level needs something taught later. Run it before adding, moving or
  removing a level.
- The list gives solutions away. Mike plays the levels too, so never put a solution, or the trick
  of a level Mike hasn't solved, in anything they see.

## Building a level (puzzle games)

1. Write the trick in one sentence. If another level has the same one, it needs a different idea.
2. Say what a player will try first and why it fails.
3. Make the trick the only way through. Play it looking for a cheaper way, then give it to a blind
   playtester.
4. **Prove it with a search when one finishes fast.** State the trick as a yes or no check on a
   finished playthrough, then search with it forbidden: "no solution" proves the level forces it.
   For a level where the trick should fail, search with it required. Also search with each piece
   removed, to find pieces that do nothing. Put a hard time limit on every search; one that timed
   out proves nothing.
5. A search doesn't say whether a level is good. A level can pass every check and still be an old
   level plus a chore, or play itself. That takes the lessons and a playtest.
6. The same check finds levels: change small rooms at random, keep the ones that pass, then simplify
   by hand.
7. After changing a rule, run every level's stored solution and the searches again.

## A gym or gallery

A dev page with every device, effect, state and odd case, each in its own tiny scene with its own
link. It lets Mike look over everything at once and lets you check a change everywhere.

- Play scenes in the **real game**, never in a copy of its drawing code, so they can't go stale. Use
  throwaway storage so they never touch real saves.
- A new device, state, effect or sound gets its scene in the same change.
- A check opens every scene, and fails when something in the game has none.

## Sound

- A **sound board** page plays every sound the game makes, from the game's own sound code, next to
  the options waiting on Mike. Include a button that plays a short run of them in a row, because
  sounds that are fine alone can clash.
- Making and checking them: `steering/rules/sound-handmade-first.md` and the `sound-gen` skill.

## Tests and measurements

- **Pin the rules.** One tiny test per rule of the game, named with a plain sentence. Keep the rules
  apart from the drawing so these run in a second. A failing rule test means the rules changed: only
  edit it if Mike decided that. Break the code on purpose once to see each test fail.
- **Measure balance** by playing headless with simple scripted players, then leave slack, since real
  people play less cleanly. Rerun it when a rule or the starting layout changes.
- **Check that each purchase or upgrade changes the result.** If a third worker adds nothing, something
  else is the bottleneck and there's no decision to make. Fix that before tuning prices.
- **For timing and dexterity,** script a clumsy player (early and late presses, uneven frame rates)
  and make sure every jump or window works at human precision.

## Finding out what happened

- Give the game a dev switch (`?dev`) that shows a "copy state and moves" button, plus a tool that
  replays the paste. A longer game keeps a play log instead. When Mike says something odd happened,
  read that before asking them.
- A game with a long run gets a link that starts at a later stage with everything in place, so Mike
  can try the late game without playing up to it.
- Dev tools stay hidden from players and are easy to take out.

## Playtests

- After a meaningful change, run the blind playtester (Darby; `../../docs/WORKING.md`, "Before you
  show it"). Ask for difficulty and fun out of 5, what they tried first, and where they got stuck
  or bored.
- Say plainly that it was an AI playtester. Real players beat it: when Mike or someone they watched
  plays, write down what they said in their words, and trust it over your difficulty guess.
- **Scripted players and blind playtesters find different things.** Scripts say whether the numbers
  work, a playtester says whether the game explains itself. When scripts say easy and the playtester
  says hard, look for a missing or wrong signal before changing numbers.
- Browser automation adds seconds to every action, so compare with Mike's own pace before changing a
  time limit. If anything in the game was faked for the test (a model's replies, another player),
  say so.
- Write down praise as said, about the moment it was said about. "That was fun" about one round
  isn't a reason to build the game around it.
- When a player gets stuck, first ask what the level assumed they knew.

## Working examples to copy

In the `sketches` repo unless it says otherwise.

| What | Where |
|---|---|
| Trick list with its order check | `time-combinator/concepts.mjs`, `tools/check-concepts.mjs` |
| Searches that force or forbid a trick | `time-combinator/tools/play-search.cpp`, `check-levels.mjs` |
| Gym in the real game | `time-combinator/gym/`, `gym.check.cjs`; clanker-tycoon's `gallery.html`, `src/cases.js` |
| Gym as a level of the game | `GYM` in `marble-computer/examples.js` |
| Rule tests | `time-combinator/rules.test.mjs` |
| Sound board | `time-combinator/sounds.html`, `marble-computer/sounds.html` |
| Balance runs, play logs | clanker-tycoon's `tools/balance.mjs`, `tools/playlog.mjs` |
| Clumsy scripted player | `perspectivent/course.test.mjs` |
| Copy and replay a run | `time-combinator/dev.js`, `tools/moves.mjs` |
| Ideas list, decision log | clanker-tycoon's `docs/ideas.md`, `docs/decisions.md` |

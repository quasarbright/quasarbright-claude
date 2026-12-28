---
name: make-game
description: How to work on any of Mike's (quasarbright) games, puzzle or not - the order of work, keeping a list of tricks, building and proving levels, gyms and galleries, sound boards, rule tests, balance checks, blind playtests and the ideas list. Use when starting a game, or when adding or changing a mechanic, level, enemy, item, sound or effect in one.
---

# Working on a game

This is how to work. What makes a game good to Mike is in the live taste store, `guides/game-design`.
Read it and the `notes` first (the `persona` skill, "The store"). Mark, the game designer persona,
holds proposals to them.

Everything here applies to every game unless it says **puzzle games**. Set up each tool when the
game first needs it. A one-evening toy may only need the ideas list and a playtest.

**Check the list before the first build Mike plays,** and again when a kind of thing is added (the
first sound, enemy or effect). Go through the ideas list, trick list, gym, sound board, rule tests,
run recorder and blind playtest. Each one exists, or your handoff says in a few words why this game
doesn't need it yet. A game with sounds needs the sound board, and one with several enemies, devices
or effects needs the gym.

A game that calls a language model while you play also needs the `llm-game` skill.
A game with guards or anyone to hide from also needs `stealth.md`, next to this file.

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

## Show everything that happens

Mike, 2026-12-25: "I'm all about visual feedback. Anything that you do or anything that happens in the world
should be reflected and communicated to the player." This holds for every game.

- **Keep a feedback table** in the design doc: every player action, every event in the world and every state a
  character can be in, each with what the player sees, what they hear and where. A row with nothing to see
  isn't finished.
- **Include what's easy to forget:** an action that's refused or has run out, a state ending as well as
  starting, something about to happen, and characters changing their minds.
- **Put the sign on the thing it's about,** such as a mark on the guard who noticed you, before adding one to
  the edge of the screen.
- **A rule that can't be shown gets changed.** When the game hides things on purpose, find a sign that belongs
  to its world: in a game played in the dark, a guard says a line and the sound shows them.
- A new action, event or state gets its row in the same change. Before showing a build, go down the table and
  check each row in the game.

## The ideas list

Keep one file in the repo (`TODO.md`, or `docs/ideas.md` when it grows) with every idea in a line or
two, under Now, Next, Maybe and Dropped. Dropped ideas keep a one-line reason so nobody pitches them
again. "Write it down" and "P1" mean this list, not a build. Mike wants a list like this for every
project, not only games. What Mike has asked for goes on the to-do list (`steering/STEERING.md`), which in
a Claude project is a separate file. In a plain session both can share `TODO.md`, with the asks first.

## Tricks

- **Keep a list of tricks,** in Mike's names where they named them, with the level or situation that
  teaches each one. Add to it the day a trick turns up.
- **Look for them on purpose too:** make a table of every piece against every piece and play each pair
  in an empty room. An empty square is a pair nobody has tried.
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
6. Once a level works, rebuild it clean from its one idea. Levels found by fiddling keep leftovers.
7. The same check finds levels: change small rooms at random, keep the ones that pass, then simplify
   by hand.
8. After changing a rule, run every level's stored solution and the searches again.

## A gym or gallery

A dev page with every device, effect, state and odd case, each in its own tiny scene with its own
link. It lets Mike look over everything at once and lets you check a change everywhere.

- Play scenes in the **real game**, never in a copy of its drawing code, so they can't go stale. Use
  throwaway storage so they never touch real saves.
- A new device, state, effect or sound gets its scene in the same change.
- A check opens every scene, and fails when something in the game has none.

## Settings and controls

Name them with the standard terms players know ("Aim Sensitivity", "Aim Assist", "Field of View"), never a
description of your own ("Aiming speed"). Look up what well-known games call it first; `docs/DESIGN.md`, "UI
copy", lists common ones.

## Sound

- A **sound board** page plays every sound the game makes, from the game's own sound code, next to
  the options waiting on Mike. Include a button that plays a short run of them in a row, because
  sounds that are fine alone can clash.
- Making and checking them: `steering/rules/sound-handmade-first.md` and the `sound-gen` skill.

## Tests and measurements

- **Pin the rules.** One tiny test per rule of the game, named with a plain sentence. Keep the rules
  apart from the drawing so these run in a second. A failing rule test means the rules changed: only
  edit it if Mike decided that. Break the code on purpose once to see each test fail.
- **Graph new animations** with the `smooth-motion` skill before filming a clip of them. It catches choppy
  timing, not bad poses.
- **Measure balance** by playing headless with simple scripted players, then leave slack, since real
  people play less cleanly. Rerun it when a rule or the starting layout changes.
- **For timing and dexterity,** script a clumsy player (early and late presses, uneven frame rates)
  and make sure every jump or window works at human precision.

## Finding out what happened

- Give the game a dev switch (`?dev`) that shows a "copy state and moves" button, plus a tool that
  replays the paste. A longer game keeps a play log instead. When Mike says something odd happened,
  read that before asking them.
- Dev tools stay hidden from players and are easy to take out.

## Playtests

- After a meaningful change, or once per batch in a project, run the blind playtester (Darby; `../../docs/WORKING.md`, "Before you
  show it"). Ask for difficulty and fun out of 5, what they tried first, and where they got stuck
  or bored.
- Say plainly that it was an AI playtester. Real players beat it: when Mike or someone they watched
  plays, write down what they said in their words, and trust it over your difficulty guess.
- Browser automation adds seconds to every action, so don't change a time limit on its word alone. If
  anything in the game was faked for the test, say so.
- When a player gets stuck, first ask what the level assumed they knew.
- **Trust what testers struggled with, not the fix they suggest.** Find the cause first, and look for
  a change to the layout or the rule before adding a hint. Don't tell the next tester what changed.

## Habits seen in one game so far

Examples to weigh, not rules. All are from Clanker Tycoon, a management game built over weeks by several
sessions. Use one when the reason it worked there holds for your game.

- **Prove the smallest loop before building around it.** One shift, then one quarter on an existing
  floor, came before any progression. It worked because problems were cheap to find: the first
  measurement showed a third worker added nothing. Suits games with layers of money or progression.
- **Check that each purchase changes the result.** That same measurement: the supply belt was the
  bottleneck, so hiring wasn't a real decision until the belt was faster. Suits games with an economy.
- **A big restyle starts as a clickable mock** with a tour of every screen. Mike loved it, gave all the
  notes at once, and approved the build after one more round. Suits a restyle of many screens. For one
  screen, ordinary mocks are enough.
- **Playtest again after a restyle.** Five odd rules only read as bugs once the game looked finished.
- **Keep a decision log** (`docs/decisions.md`): the question, options, what Mike picked in their words,
  why, and the evidence. Old entries stay, and new ones say what they replace. It helped because sessions
  change over and rulings were often reversed. Too much for a small game.
- **A link that starts at a late stage,** because Mike doesn't have the patience to play up to it each time.
  Asked for, not built yet. Suits long runs.
- **When scripts say easy and the playtester says hard, look at the signals first.** Robots kept old
  orders without saying so and a stuck one said "Working". Fixing that was enough to leave the numbers
  alone. Suits games where things run on their own.
- **Write down praise as said.** Mike called one moment fun, it was recorded as "the fun", and Mike
  corrected it: "It could get annoying."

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

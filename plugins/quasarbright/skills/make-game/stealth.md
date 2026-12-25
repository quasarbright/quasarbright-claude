# Stealth games

Read this when a game has someone to hide from. It's a checklist from research into Metal Gear Solid V,
Dishonored 2, Hitman, Mark of the Ninja and Game Maker's Toolkit's (GMTK) School of Stealth videos. These are
defaults to weigh, not Mike's rulings: his own lessons in the taste store win.

## What guards do

- **Give them clear states:** calm, suspicious, chasing, searching, calm again. Every change of state has a
  cause the player can see.
- **Noticing takes time.** It's faster up close and in light, and drains when the player gets out of sight.
  Partway, one guard comes to look and calls nobody. Dishonored 2 fills a lightning bolt over the guard's
  head. A small mistake then costs a detour and not the try.
- **Guards never cheat.** They use the same senses to chase as to notice, and go to where they last saw or
  heard the player.
- **Only guards near enough to hear a shout join in.** The whole building knowing at once feels unfair.
- **Keep searches short.** Waiting in a hiding place for the reset is the dull part, and it sends players to
  the restart button. Guards can stay warier afterward (MGSV, Arkham Asylum).

## What the player can do

- **Information, then movement.** The rhythm is to look, plan, then go. Information that is free and complete
  flattens it, so limit it by time, range or risk.
- **A way to move guards.** A noise somewhere else is the classic one (Hitman, Thief). Limit it, because
  endless distractions become the answer to everything.
- **Taking guards out needs a cost.** Each one removed makes the level emptier and simpler. Costs used
  elsewhere: they wake up, others find them, more arrive, the score drops.
- **Two guards who watch each other** make a harder problem than two apart.

## What the player is shown

- **Whether they can be seen or heard right now,** before it matters. Stealth is frustrating when players
  think they're hidden and aren't.
- **How far a noise will carry, before they make it** (Mark of the Ninja).
- **How close each guard is to noticing, and where that guard is.**
- **Where the guards think the player is.** Splinter Cell Blacklist leaves a white outline there.
- **The end of a search as clearly as its start,** with a line or a sound.

## Getting caught

- An instant loss only suits a tiny level with a quick restart. Otherwise leave steps between a mistake and
  the end: glimpsed, investigated, chased, hurt, caught. Near misses are the stories people tell.
- Put a checkpoint between encounters. Long replays teach players to repeat the one safe trick.
- Don't grade a first run on never being seen. Show that goal after they've done it, or on a second run.

## Checking it

- Script a careful player who knows only what the screen shows. A search that knows where every guard is
  proves a win exists and says nothing about how hard it is.
- Script the dull plans too, and make sure they lose: creep the whole way, wait in a corner and shoot
  whoever comes, throw a distraction and walk in without looking.
- For each catch, measure how long before it the guard first showed up on screen or in sound.

**One game so far (Lights Out, a first-person stealth game in the dark):** those scripts paid off. They showed
that three bullets let a player clear the room from a corner in 60 of 90 tries, and that one more guard arriving
per later shot stopped it. The bots are clumsy, so compare their numbers between versions and don't read them as
how often a person would win.

## Sources

GMTK's School of Stealth:
[part 1, how guards see and hear](https://amara.org/subtitles/4SwBdOk0E4LH/en/1/download/How%20Stealth%20Game%20Guards%20See%20and%20Hear%20%20School%20of%20Stealth%20Part%201.en.txt),
[part 2, gadgets](https://amara.org/subtitles/WhRzE9B9SAIb/en/1/download/The%20Five%20Types%20of%20Stealth%20Game%20Gadget%20%20School%20of%20Stealth%20Part%202.en.txt),
and part 3, on detection, in [a set of transcripts](https://huggingface.co/datasets/taesiri/GMTK-Transcripts). Also
[MGSV's failure spectrum](https://www.pcgamer.com/metal-gear-solids-failure-spectrum),
[Mark of the Ninja's five rules](https://www.pcgamer.com/stealth-game-design-mark-of-the-ninja) and
[Hitman's AI](https://gamedeveloper.com/design/the-ai-of-hitman-2016-). Part 3 was read in full, the rest as
summaries. No video was watched.

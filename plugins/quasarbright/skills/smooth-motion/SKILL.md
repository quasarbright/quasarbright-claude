---
name: smooth-motion
description: Check that an animation is smooth by graphing its values over time, frame by frame - positions, angles, sizes, the camera. Use in any of Mike's (quasarbright) projects when you add or change an animation, transition or camera move in a game or page, before sending a clip (slow motion above all), and whenever Mike calls something choppy, jumpy, jittery or snappy. Skip it for finished manim renders, which have their own jump check.
---

# Smooth motion

Mike, 2026-12-25, after slow-motion clips came out choppy: "there should be some kind of skill for
making sure things are smooth by using value graphs". Stills can't show choppiness, and a clip's file can
run at 60 frames a second while the thing in it moves only ten times a second. So write down where
things are on every drawn frame, graph it, and read the graph.

This checks **timing only**. A hand that glides through a head, or an arm bent backwards, passes. Poses
need their own tests and close-up pictures from several sides ("What it can't see", below).

## 1. Sample what's drawn

Write one JSON file: `{ dt, tracks: { name: [number or [x, y, z], one per drawn frame] }, marks: { label: frame } }`.
`dt` is the seconds of animation per frame. `marks` (optional) names moments, such as `release` or `hit`.

- **Read the drawn objects, after the frame is drawn,** never the state behind them. The rules can be
  smooth while the picture holds a pose, or the other way round.
- **Step the clock yourself,** a fixed amount per frame, so a slow headless browser doesn't add its own
  stutter. Skip the pictures while sampling, which turns minutes into seconds.
- **Sample at the speed Mike will see.** Slow motion gets its own run at the slowed step: at a fifth of the
  speed, `dt` is 1/300.
- **Plot the things the eye follows:** the tips of what's moving (hand, weapon, foot), the joints between,
  the body, the camera, and the body measured from the camera. When two things move on different clocks, only
  the last one shows it. Joint angles and slow body turns mostly add noise. Unwrap angles, so going from
  359° to 0° isn't a jump.

For a game, put a small sampler in its repo's dev tools, next to whatever films its clips. For elements on
a page (cards, menus, transitions):

```sh
node <this skill>/sample-page.cjs http://localhost:8123/ '{"card": ".card"}' 1.5 motion.json "document.querySelector('.card').click()"
```

A last argument of `5` samples it five times slower.

## 2. Graph it

```sh
node <this skill>/motion-graph.mjs motion.json graph.svg
```

It prints each track's faults and draws its values, with its speed in yellow below. **Look at the graph as a
picture** (render the SVG to PNG), because the speed line shows trouble the limits miss.

| It says | It looks like | Usual cause | Fix |
|---|---|---|---|
| steps | the speed drops to nothing and comes back, over and over | the pose changes on a slower clock than the picture | draw between the last two steps, by how far the clock is into the next one |
| pulse every N | a sawtooth in the speed at an even beat | the same, hidden under easing. N frames × `dt` is the slow clock's step | ease on the drawn frame's time, or draw between steps |
| jumps | one tall spike | a pose swapped, a limit or clamp that switches on, a target that changed, the short way round flipping | blend into the new pose, and make limits push gradually |
| stalls (shaded) | flat | a hold, or a gap between two moves | fine if meant |

**Flags are prompts to look, not verdicts.** The start of a fast swing, a hit and a hold are meant to be sudden or
still. One or two steps where something turns around
are normal too. Judge each one, and keep the list of the ones you left with a reason each. Don't smooth away
the snap that gives a hit its weight.

A limit can cause new jumps: clamping joints to what an arm can do made one game's hands snap by up to
0.45 m. Graph again after every fix, not only the first.

## 3. Prove it and keep it

- Keep a before and an after graph of the same move. The fault has to be there in the first and gone in the
  second.
- Import `faults(values)` from `motion-graph.mjs` (copy it into the repo) in a test that runs over **every**
  animation, so a new one is checked too.
- Then watch the clip itself. Send Mike the clip, not the graph, unless they ask for it.

## What it can't see

- **A wrong pose that moves smoothly.** Test joints against what a person can do, test for parts passing through
  each other, over every moment and not only the key poses, and look at close-ups from several sides.
  In the case this skill came from, the arm tests passed on two poses Mike rejected at a glance.
- **Frames dropped by slow code,** because the clock is stepped. Measure frame times in a real browser for that.
- **Stutter in a finished video.** `video-review` has a jump check for renders, and `narrated-video` says how to
  slow footage: make more frames, never stretch the ones there are.

## Limits it uses

Found on one game's axe swings (Ymirfall, aot, 2026-12-25), so expect to adjust them: a jump moves at least 3.5 times
the 70th percentile of the 7 frames on either side; a step is under 12% of the nearby peak with real motion on
both sides; a pulse is four or more evenly spaced peaks, at most 13 frames apart, with dips of 20%. Moves
under 0.001 units don't count, so pass a smaller `small` for things measured in tiny units.
`motion-graph.test.mjs` has a passing and a failing case for each. When it misses something Mike sees, add
that case there first, then fix the script.

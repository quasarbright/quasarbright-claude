---
name: new-project
description: Scaffold a new on-brand web project for Mike (quasarbright) — wires the shared cohesion lib (footer, control panels, OpenRouter runtime), the dark theme, and a distinctive per-project identity via the frontend-design skill. Builds straight away when the ask is clear, and by default puts it on GitHub Pages for him to play. Use whenever Mike wants to start building a new web project/sketch/tool. Does NOT add it to the portfolio (separate skill).
---

# New project scaffold

Start a new web project the right way so Mike never has to re-explain the conventions. Read
the plugin's `docs/DESIGN.md` (`../../docs/DESIGN.md` relative to this skill's folder) first. When the ask is clear, go
straight through: scaffold it, build what he asked for, and give him a GitHub Pages link to play.
The portfolio is separate and never part of this skill.

## 1. Decide the lane

- Every project gets its **own visual identity** — there's no "throwaway" tier that skips this.
  Single `index.html`, living either in the `sketches` monorepo (`~/GitHub/sketches/<slug>/index.html`)
  or its own repo `~/GitHub/<slug>/`. Default to `sketches/`; use its **own repo** only when the
  project needs more than raw vanilla HTML+JS+CSS — a framework (React, etc.), a build step, a
  package.json, anything that isn't a static page opened directly. If it could go either way, use
  `sketches/` and say so; it can move later. A new public repo needs Mike's yes, and a cloud session
  can't create one, so ask for it in one line early and keep building while you wait.
- Also determine: **is it an AI project?** (uses OpenRouter / an LLM) → wire the shared key runtime.
- Also determine: **is it a fullscreen canvas sim?** → use the fullscreen kit (floating panel, control
  bar, readout, footer overlay) vs. a normal centered tool page.

## 2. Shared-lib import path

- Sketch in the monorepo: `../shared/cohesion.css` / `../shared/cohesion.js` (relative).
- Standalone repo: the absolute canonical URL
  `https://quasarbright.github.io/sketches/shared/cohesion.css` (+ `.js`).
  (Requires the `sketches` repo to be deployed — it is the single source of the design system.)

## 3. Identity

Invoke the **`frontend-design`** skill (not installed in cloud sessions: do this step yourself there) to design a distinctive identity *grounded in the subject's
own world* (palette 4–6 named hexes, a display+body+mono type pairing, a signature element, a hero
that's a thesis). Then apply it by **overriding CSS tokens on `:root`**
(`--bg --panel --panel-2 --border --text --muted --faint --accent --accent-hi --on-accent`,
`--font-ui --font-mono --font-display`) plus loading the chosen webfonts. The shared components
follow the tokens automatically (see `sketches/sandpile/` for a worked example).

## 3.5. Say the plan, then build

When the ask is clear, don't wait for a go-ahead, even for a brand-new project. Post a short
outline (a few sentences from the list below) that says you're building it now, and start in the
same turn. He can redirect while you work. Pick the name, slug and lane yourself and include them.

Wait for his answer only when the idea is big or ambiguous, meaning a wrong guess would throw away a
lot of work or change what the thing is (`../../docs/WORKING.md`, "Check alignment when it matters").
Then restate your understanding or show a few options with a recommendation, and say that you're
waiting. A small open detail isn't a reason to wait: choose, say what you chose, and go on.

What the outline can cover:

- **Concept** — one line: what the thing is, and if there's a dual reading or hook, what makes it
  distinctive.
- **Mechanic** — how it actually works, briefly.
- **Palette** — the key hexes and what they're for.
- **Type** — the display/body/mono pairing, naming the actual typefaces and one line each on why:
  what mood or texture each face brings, and how it plays off the others (e.g. a feral high-contrast
  display serif against a plain utility sans reads as "wild thing, calmly instrumented").
- **Signature motif** — the one memorable element and *why* it's grounded in the subject, not
  decoration bolted on.
- **Where** — the lane, slug and the Pages link it will have. Optionally, one or more existing projects it takes
  structural or visual inspiration from (not required, but call it out when it's following one
  closely, e.g. "follows sandpile's GPU ping-pong structure and token-override approach") — naming
  several is fine if different aspects come from different places.

## 4. Scaffold (starter template)

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>PROJECT TITLE</title>
  <link rel="stylesheet" href="RELATIVE_OR_ABSOLUTE/shared/cohesion.css" />
  <script type="module" src="RELATIVE_OR_ABSOLUTE/shared/cohesion.js"></script>
  <!-- webfont <link>s + a <style> block with :root token overrides -->
</head>
<body>
  <!-- content: a centered .page for tools, or a fullscreen <canvas> for sims -->

  <!-- sims: <control-panel floating title="…"> …controls… </control-panel> + <div class="control-bar">…</div> -->

  <mike-footer></mike-footer>            <!-- normal page: footer at bottom -->
  <!-- fullscreen canvas: <mike-footer overlay></mike-footer> (bottom-pinned overlay) -->
</body>
</html>
```

Component/CSS reference (all read the tokens): `<control-panel [floating] [collapsed] title>`,
`<about-modal label>` (only when Mike asks, see 4.5), `<mike-footer [overlay]>`, `<openrouter-key>`; classes `.page .panel .btn
.btn-primary .control .control-head .dropzone .control-bar .readout .section-label .title`, and the
editor tool rail `.tool-rail [.phone-split] > .tool-group > button.tool[.is-active]` (see `../../docs/DESIGN.md`
"Editor layout"). See the kitchen-sink at `sketches/index.html` and the fullscreen demo at
`sketches/sim.html`.

## 4.5. No about modal unless Mike asks

Don't add an about modal, or an "about" or "?" button, by default (Mike, 2026-12-23). The page has to
explain itself without one: hint lines, tooltips and an empty state that says what to do first. If a
project seems to need a longer explanation, ask him in one line and leave it out until he says yes.
Projects that already have one keep it until he says otherwise. The attribution footer is still
required.

When he does ask for one, it should make a reader actually understand how the whole thing
works: ideas built up in order, plain words before names, and a small live diagram for each idea
that runs the project's real code. **The gold standard is `sketches/draw-maze/` and
`sketches/fireflies/`**: read both about modals before writing one. Follow
**[about-modal.md](about-modal.md)** (content, voice,
diagrams, lifecycle, verification), and load the `/explain` skill while writing it. Write it once
the mechanism has settled, not at scaffold time, since the explanation has to match what the
code actually does.

## 5. AI projects (OpenRouter)

- For a game, read the `llm-game` skill too.
- Put `<openrouter-key></openrouter-key>` in the project's settings modal, alongside a **per-project
  model selector** (model is per-project; the key is shared site-wide via localStorage).
- Make LLM calls with the shared wrapper: `openrouterChat({ model, messages, onToken })` — it injects
  auth + attribution headers, streams, and re-prompts on a bad key. Import from the module or use
  `window.cohesion`.
- `?api-key=…` auto-populates and self-strips (handled by the lib on load) — for pre-keyed friend links.

## 6. Put it on GitHub Pages for Mike to play

This is the default for every new project, and his standing go-ahead for a new sketch's first push
(Mike, 2026-12-25). Skip it only
when he says not to, or when the push policy (`../../steering/push-policy.md`) says that project
needs his approval first.

- **Sketch (most projects):** pushing `sketches` master deploys it, and pushing there is free. Commit
  only your own folder and push as you go, work in progress included, starting with the first version
  that loads. It's live at `https://quasarbright.github.io/sketches/<slug>/`.
- **Own repo:** once he has said yes to the repo, set it up with `/deploy`, Case B. If it has a build
  step, Pages has to serve the built output, not the source.
- **Don't hold the push for a favicon pick.** Set `theme-color`, push, and show the favicon candidates
  from `/deploy` later, once the look has settled.
- **Before you send him the link,** run `../../docs/WORKING.md`'s "Before you show it" and check that
  the live URL serves your version (`/deploy`, "After deploy"). Pushing early is fine; telling him
  to play it means it's ready.
- **Send the Pages link itself,** never a raw githack link or a localhost address, with a line on what
  to try first.
- If this session can't push to master, push its branch and say so right away, so someone who can
  push it gets it live.

## 6.5. Local server, for testing

Use a local server for your own checks while building. In a cloud session, start it with the Bash
tool's `run_in_background` (see `../../steering/rules/cloud.md`). On the laptop, use the commands
below, and `open` the page for him only when he wants to play it locally.

For a **sketch in the monorepo** (imports `../shared/cohesion.*` by relative path), the server
root must be `sketches/` itself, not the sketch's own directory — otherwise `../shared/...`
resolves above the server root and 404s/503s, breaking the page silently while it still loads (a
real bug hit building `contagion`: serving from the sketch dir left the page running with no CSS/
components, easy to misdiagnose as something else):

```bash
cd ~/GitHub/sketches && (nohup python3 ~/GitHub/cutwist/.claude/serve.py <port> ~/GitHub/sketches >/tmp/http_<slug>.log 2>&1 &)
open http://localhost:<port>/<slug>/index.html
```

For a **standalone repo** (absolute `https://quasarbright.github.io/sketches/shared/...` import),
serving from the project's own directory is correct as normal:

```bash
cd ~/GitHub/<slug> && (nohup python3 ~/GitHub/cutwist/.claude/serve.py <port> ~/GitHub/<slug> >/tmp/http_<slug>.log 2>&1 &)
open http://localhost:<port>/index.html
```

**Start it from Bash exactly like this, detached** (`nohup … &` inside a subshell). The process
outlives the session (it's re-parented to launchd), which is how cutwist's server has stayed up for
days. Don't start it with the Browser pane's `preview_start` — the pane owns that process and it
dies whenever the pane or session closes. Don't set up a launchd agent, cron job or login item
either; Mike doesn't want an OS service for this. A `launch.json` entry for the project is fine
(it lets the Browser pane attach), but the server itself comes from the command above.

`serve.py` is a plain static server that sends `Cache-Control: no-store`, so edited ES modules
never go stale on refresh (plain `python3 -m http.server` lets the browser cache them, which
crashes a new page against an old module).

- Pick a free-ish high port (e.g. 8930-8999) and vary it per project to avoid clashing with a
  server left running from an earlier session.
- Use a local server, not `file://` — relative `<script type="module">` imports and Chrome browser
  automation both misbehave against `file://` URLs.
- Browser automation (`mcp__claude-in-chrome__*`) is unreliable for verifying canvas/animation/timing
  behavior — tool round-trips introduce multi-second gaps that make it look like animations are
  broken when they aren't (screenshots land at unpredictable points in a loop). Check motion
  with headless Playwright instead, stepping the page's clock and looking at the frames. Static
  layout/DOM checks are fine with browser tools.

**Once he's using a local server for a project, leave it running.** Mike keeps using the same tab —
don't kill the server, start a second one on a different port, or re-run `open` after subsequent
edits. Static assets (HTML/CSS/JS) just need a page refresh, which is his to do. Only touch the
server again if it's actually died (check with `lsof -nP -iTCP:<port> -sTCP:LISTEN` before
assuming) or he asks you to restart it — and then restart it with the same detached command.

## Hard rules (from the plugin's docs/CLAUDE.md and docs/DESIGN.md, `../../docs/`)
- **No p5js.** Always include `<mike-footer>`. Dark theme by default.
- **Namespace your CSS classes** — don't reuse cohesion's reserved names (e.g. use `.plate-readout`,
  not `.readout`) or you'll inherit its styles.
- Do not add it to the portfolio here. That's `/publish-to-portfolio`, when Mike asks.
- **Copy presented as Mike's speaks as him:** about modals, start screens, pitches, README text.
  Write "my" and "I" ("my 2048 AI from 2020"), never "Mike's" or "Mike wrote". The footer is the
  only place his name appears.

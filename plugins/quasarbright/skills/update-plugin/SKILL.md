---
name: update-plugin
description: Change Mike's quasarbright plugin itself (its skills, docs, steering, push policy or hooks), publish the change, reinstall it locally and tell every other running session, project thread and project coordinator. Use whenever a quasarbright skill or doc needs editing, including on your own initiative after Mike corrects something a skill covers.
---

# Updating the quasarbright plugin

The plugin lives in **github.com/quasarbright/quasarbright-claude** (branch `master`). GitHub is
the single source of truth. Every installed copy (laptop, cloud sessions) is a cache of it.

## Where to edit

- On Mike's laptop: `~/GitHub/quasarbright-claude`. Run `git pull` before editing.
- In a cloud session: the repo is attached to the project; clone it if it isn't in the session.
- Never edit `~/.claude/plugins/cache/...`. An update overwrites it.

Layout: `plugins/quasarbright/` holds `skills/<name>/SKILL.md`, `docs/`, `steering/` and
`.claude-plugin/plugin.json`. `hooks/hooks.json` injects `steering/*` plus `docs/CLAUDE.md`,
`TASTE.md`, `WORKING.md` and `PROJECTS.md` at every session start; `DESIGN.md` loads on demand.
Taste (the lessons from his verdicts, persona files, the screenshots of his verdicts) lives in the
live taste store, a private artifact, not this public repo: adding to it needs no publish (the
`persona` skill). This plugin holds how personas and reviews work; the store holds what they've
learned. How to read and save there is the store's own `start/here`. Each hook's output must stay under about
10,000 characters, or Claude Code shows only a 2KB preview and saves the rest to a file. When a file
grows or a new always-on file is added, put it in its own hook entry and check with `wc -c`.

## Publish

1. Make the edit. Skills and docs are general: they apply to all of Mike's projects, so write
   the general process or lesson and leave out the project it came from (its names, assets and
   one-off problems). Project specifics go in memory. (Mike, 2026-11-22: the new image-gen skill
   was full of werewolf-game details.) Before adding a rule, ask which other project would need it. If it has only been seen in
   one project but could help others, add it as an example with its context instead of a rule: where
   it's from, why it worked there, and what it may suit (`../../docs/WORKING.md`, "Don't overfit any
   lesson"). This repo is public, so name only public projects.
   Keep paths relative to the skill (`../../docs/TASTE.md`), never `/Users/...`.
   Never write a dollar sign directly followed by a digit in a SKILL.md, including this sentence's
   own examples. When a skill is invoked with arguments, dollar-digit is replaced by an argument
   word, so a price of five cents comes out as "an.05". Write amounts as `0.05 USD`.
2. Bump `version` in `plugins/quasarbright/.claude-plugin/plugin.json` (patch for wording, minor for
   a new skill). Installed copies are cached by version, so without a bump an update may not
   pick up the change.
3. `claude plugin validate .` from the repo root; fix any error.
4. Commit with a message naming what changed and why, and push to `master` directly. No PR.
   This repo is Mike's own config, so no approval is needed.

## How sessions get it

Since 0.33.0 the start hooks download `master` from GitHub at every session start and load the docs and
steering from there (`hooks/latest.sh`; the installed copy is the fallback when the download fails). The
first lines of a session say which version loaded. Skills still load from the installed copy, so the
start text and a hook (`hooks/newest-skill.py`) point Claude at the newer SKILL.md when they differ. So a
push reaches every new session by itself, and refreshing the installed copy only matters for changes to
the hooks themselves. `bash hooks/latest.test.sh` tests all this; run it after touching the hooks.

## Reinstall where you are

```bash
claude plugin marketplace update quasarbright-claude
claude plugin update quasarbright@quasarbright-claude
```

On Mike's laptop these commands do nothing: the plugin isn't installed through the CLI there. The
desktop app syncs it from his claude.ai account, which never re-reads GitHub by itself. After
pushing, tell Mike to refresh the quasarbright-claude marketplace in claude.ai's plugin settings,
then run `/reload-plugins`.

A running session keeps the skill list it started with. To use the new version right away, read
the changed SKILL.md from the repo; new skills and steering load fully in the next session.

## Tell the other sessions

So Mike doesn't have to reload plugins everywhere, tell every session that might use the changed
skill, using whatever messaging tools this session has:

- Other Claude sessions on the laptop or in the cloud (for example `ListAgents` + `SendMessage`, or
  the remote session tools' `list_sessions` + `send_message`).
- Threads working right now in the current project (`list_threads` + `message_thread`). Don't wake idle or
  paused ones; the coordinator tells them when they next get work.
- The coordinators of all Mike's other projects, on every update (next section).

Skip sessions that are finished or clearly unrelated. The message says, in two or three lines:
which skill or doc changed, what's different, the new version, and to run the two commands above
and re-read the changed file before using that skill again. A recipient should not edit the plugin
in response unless it has its own lesson to add.

### The other projects' coordinators

Mike, 2026-12-23: every time the plugin is updated, message all of the other project coordinators.
Every pushed version counts, small ones too, and no project is skipped as unrelated. If one piece
of work pushes several versions, one message after the last push covers them.

- **Only a coordinator can reach other projects.** It finds each project's coordinator with
  `resolve_project_session` and messages it with `send_message`. To a thread, other projects read
  as not found, so a thread sends its own coordinator the finished text with `message_coordinator`
  and asks it to send that to every other project.
- **The project where the update was made messages every other project directly.** Don't ask one
  project to pass it to another.
- **The text ends with what to do with it:** "Tell your own running threads that use this. Don't
  send it on to other projects." A coordinator that receives it does just that, so the news doesn't
  loop.
- **A session outside any project** that can't reach the coordinators says so to Mike, with the
  text ready for him to paste into a project chat.
- Report which projects were reached and which weren't. Never say they were told before the sends
  came back.

## Then

Tell Mike in one line what changed and which sessions and projects you notified.

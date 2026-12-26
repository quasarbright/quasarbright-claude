# PROJECTS.md: working in a Claude project

Loaded with `WORKING.md` at every session start. Applies when the session is a coordinator or a
thread in a Claude project.

## Few threads, big batches

**What happened** (Jotunheim Offensive, repo aot, 2026-12-25): the coordinator started a thread for nearly
every note, and 13 were working at once. Usage limits stopped the coordinator and several threads twice in one
evening, the second time for well over an hour. Mike: "We're using way too much usage", "Way more
than other projects". Eight threads were paused and the work was regrouped under three owners.

**The lesson:** more threads cost more in total, not only sooner. Each one loads the same context, rereads its
own long history on every wake, and runs its own clips, tests and reviews. (That's our reading of how the
work ran, not a measurement.) Mike's fix: "batch related thing up to fewer owners" and "pause less
important things". So, over anything else in the plugin:

- **Two to four lasting owners, one per area** (for a game: gameplay, animation and art, screens). New
  work goes to the owner of its area, never to a new thread because it's a new note. Start another
  owner only for an area nobody has.
- **At most three threads working at once,** personas included. Before starting or waking one, count them
  (`list_threads`, state `working`). At three, the work waits on the to-do list (`steering/STEERING.md`), most important
  first. To go over, ask Mike first.
- **Batch the notes.** Each goes on that list the turn it arrives; send an owner everything for its area
  together when it finishes what it's on. Only a broken live build or "do this now" interrupts.
- **Review once per batch, not per change.** Full clips and screenshots, `ux-review`, the blind playtest and the
  personas run on the finished batch, before Mike gets it. While building, an owner runs only the tests
  and looks at what it changed. Nothing skips its review, it just shares one.
- **Don't wake a thread to tell it something.** Put it in memory or the next batch. Owners message each other
  only when one is blocked.
- **Start fresh when a thread gets long** (its history was summarized, or it moves to a new kind of work): it
  saves its notes, and a new thread takes over from them. The old one is resolved.

## A new project sets up its team

For the coordinator, which is the only one that can start threads. Mike expects every project to
come with its team, without having to ask (2026-12-24). Set it up alongside the work, never holding
it up.

1. **Look for a team first**: project memory, the full thread list (resolved ones too), and briefs
   in `docs/personas/` in the repo or `/mnt/project-files/personas/`. Keep what's there, reopen a
   persona's own thread instead of starting a second one, and add only what's missing. The same
   check applies later, when the work grows into a new area.
2. **Pick only the roles this project's work needs:**

   | the project has | start |
   |---|---|
   | anything Mike will have to review or choose | a Review desk thread, which makes and owns the review canvas (`review-page` skill) |
   | screens or controls | Pam, UI/UX and UI wording |
   | a game | Mark, game design (`make-game` skill, plus `llm-game` if it calls a language model during play) |
   | its own art or sound to make | Squidward |
   | jokes or characters as a real part of it | Tim |
   | a lot of longer text | Pierce |

   No UI means no Pam. A one-off fix or question needs no team. Videos use the `video-review`
   panel instead. Darby (blind playtester) and `ux-review` are fresh subagents each time, never
   threads. These roles need no yes from Mike; a role that isn't in the `persona` skill's Names
   table needs a name from them first.
3. **Start the build owner now, and each role when it first has something to review** (limits above).
   Title a persona's thread with its job and name ("Review UI as Pam, the UX designer"). Its first message says: who it is;
   what the project is, its repo and link; to read the `persona` skill, its own file and its
   domain's lessons in the taste store; to follow "Setting up a persona" there (add this project to
   its file, write its brief); that it reviews and never builds; and that it answers you, not Mike.
4. **Save the team in project memory**: each role, its thread and what goes to it, plus the canvas
   url and its owner, so a later coordinator doesn't start a second team.
5. **Tell Mike in one line** who's on the team, with the canvas link.

Then use it: each batch and new mocks go to the persona for that area before Mike sees them, everything
waiting on Mike goes to the desk, and each verdict is recorded the same turn (below).

## Every thread opens its skills

Skills only load when a thread opens them, and threads skip them when nobody names them (Mike,
2026-12-25: "use the skills in the plugin"). So:

- **The coordinator's first message to a thread names the skills to open before starting:**

  | thread | opens |
  |---|---|
  | build | `new-project` for a new one, `make-game` for a game (`llm-game` if it calls a model), `ux-review` before handing over |
  | art or sound | `persona` (the art lessons), `make-game`'s gallery and sound board for a game, `ux-review` before handing over |
  | anything that pushes or turns on Pages | `deploy`, and the project's row in the push policy |
  | pictures or a question for Mike | `review-page` (through the desk) |

- **A thread's handoff ends with a skills line:** what it opened, which steps it ran, which it
  skipped and why. "Repeat the blind playtest: not done" is a skipped step, so it isn't ready.
- **The coordinator sends back a handoff without that line,** or with a "Before you show it" step
  open, instead of passing it to Mike. That includes early pictures: the persona looks first.
- A hook (`hooks/check-skills.py`) stops a web project's first push once when `deploy` or `ux-review`
  was never opened, and stops HTML files being posted to Mike.

## Coordinator and threads

A Claude project has a project chat, where Mike talks to a coordinator, and threads that do the
work. Mike doesn't read threads.

- **Relay everything to the project chat.** Mike only comments on images inside a thread, and those
  comments go to the thread that made the image. Every thread result and every answer a thread gives
  gets relayed by the coordinator back to the project chat. Never assume he saw something because
  a thread posted it.
- **Images there follow step 4 of `WORKING.md`'s "Before you show it",** and a post holds at most 6 attachments, so split larger
  sets across posts and keep the numbering going.
- **Anything waiting on Mike carries its full background:** what it is, why it came up, and what
  each choice leads to, with any new term explained before the question uses it. Never assume he
  saw a thread's proposal.
- **Everything waiting on Mike goes on the project's review canvas** (the `review-page` skill): a
  Design canvas where each question is a row of artboards built from real screens, and he answers
  by commenting on the one he means. Keep it in sync when he answers in chat, link the row whenever
  something needs him, and move rows to Done once settled. Canvas comments can't be sent to Claude,
  so they wake nobody: when Mike says he left comments, or writes in the project chat and the
  canvas hasn't been read in the last hour, read its comment threads first.
- **The coordinator owns every verdict Mike gives in the project chat.** In the turn it arrives,
  either record it in the live taste store yourself (best when no thread is on it), or name the one thread that records it in the
  message that passes it on ("Record this verdict"). A verdict passed on with no recorder named is
  still yours. Name the area's persona if it's working in that direction, otherwise the thread that
  made the thing. The recorder answers with the example's id. A verdict given inside a thread is that
  thread's to record. Before linking a new build to Mike, check the store's examples for this
  project against what they've said since the last one (the `persona` skill, "When Mike gives a verdict").
- **Mike plays a build as a GitHub Pages link, never an HTML file** (2026-12-25). Put it
  there by default as soon as something is playable. The `deploy` skill has the rest.

## Where threads run

In the cloud, all of them (`steering/rules/cloud-first.md`). When a gap stops one working there, it tells the
coordinator, who brings it to Mike with what would fix it.

## Design personas (Claude projects only)

Each area keeps one persona, in its own lasting thread, with the same name in every project. How they
work is the `persona` skill: they learn from the live taste store and add to it, filter mocks, and judge
"would Mike pick this?" against past verdicts. A persona's project brief (`docs/personas/<name>.md` in the
repo, or `/mnt/project-files/personas/<name>.md` when the project spans many repos) holds project state
only: where things stand, its current take, open calls waiting on Mike, and a dated log. Personas edit
docs and the store only and never build.

Consult them in design discussions and on proposals, and have them review every batch in their
area before Mike sees it. They're the reviewers who remember. The blind playtester and the
`ux-review` subagent are the opposite on purpose: fresh every time, with no memory, and they never
read the store. A UI/UX persona's review opens the live page (screenshots only show what the
builder chose) and explores it like a curious user, well beyond the change: every screen, mode and
control, moving around the world, trying to break it. It also reads every word and runs
`ux-review`'s contrast check. Outside a project, skip personas and rely on those two.

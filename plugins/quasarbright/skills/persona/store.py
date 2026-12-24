#!/usr/bin/env python3
"""Turn an export of the taste store into text a reviewer can read.

Export first with ArtifactData (query or list with out_dir=<dir>), which writes
<dir>/<collection>/<id>.json. Then:

  python3 -I store.py lessons <dir> [--domain ID] [--persona ID]   active lessons as markdown
  python3 -I store.py persona <dir> PERSONA_ID                     a persona's file as markdown
  python3 -I store.py misses  <dir> [--persona ID]                 examples the persona got wrong

Where the tool only offers as_file (it saves one text file instead of a folder), give that file in
place of <dir>. That works for `lessons`.

Active lessons are the ones no other record supersedes and that aren't retirements.
"""
import glob, json, os, sys


# Older game-design lessons used many topic names for the same things. Records are never edited, so
# they're filed under today's names (skills/persona/SKILL.md) when printed.
GAME_TOPICS = {
    'mechanics': 'Mechanics and tricks', 'scope': 'Mechanics and tricks', 'Rules and systems': 'Mechanics and tricks',
    'puzzles': 'Levels and puzzles', 'levels': 'Levels and puzzles', 'Level design': 'Levels and puzzles',
    'Puzzle design': 'Levels and puzzles', 'difficulty': 'Difficulty and pacing',
    'Difficulty pacing': 'Difficulty and pacing', 'Pacing and difficulty': 'Difficulty and pacing',
    'Balance': 'Difficulty and pacing', 'feedback': 'Feedback and feel', 'Keeping it a game': 'Shape of the game',
    'Shape of a run': 'Shape of the game', 'physical machines': 'Simulation',
}


def topic_of(r):
    t = r.get('topic')
    return GAME_TOPICS.get(t, t) if r.get('domain') == 'game-design' else t


def load(d, coll):
    if os.path.isfile(d):  # one text file with a document per line, as db_query's as_file saves it
        with open(d) as fh:
            rows = [json.loads(line) for line in fh if line.strip().startswith('{')]
        return [r['data'] for r in rows if r.get('data')] if coll == 'lessons' else []
    out = []
    for f in sorted(glob.glob(os.path.join(d, coll, '*.json'))):
        with open(f) as fh:
            out.append(json.load(fh))
    return out


def active(lessons):
    gone = set()
    for r in lessons:
        gone.update(r.get('supersedes') or [])
    return [r for r in lessons if r['id'] not in gone and not r.get('retired')]


def ids_of(d, pid):
    """The persona id plus any ids merged into it (personas with mergedInto == pid)."""
    return {pid} | {x['id'] for x in load(d, 'personas') if x.get('mergedInto') == pid}


def opt(args, name):
    return args[args.index(name) + 1] if name in args else None


def lessons_md(rows, h='##'):
    lines, topic = [], object()
    for r in sorted(rows, key=lambda r: (topic_of(r) or '', r.get('createdAt') or '')):
        if topic_of(r) != topic:
            topic = topic_of(r)
            lines.append(f"\n{h} {topic or 'General'}\n")
        text = r['text'].replace('\n', '\n  ')
        if r.get('title') and not text.startswith('**'):
            text = f"**{r['title']}.** {text}"
        lines.append(f"- {text}  `[{r['id']}]`")
    return '\n'.join(lines).strip() + '\n'


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, d, rest = argv[0], argv[1], argv[2:]
    if cmd == 'lessons':
        rows = active(load(d, 'lessons'))
        dom, per = opt(rest, '--domain'), opt(rest, '--persona')
        if dom:
            rows = [r for r in rows if r.get('domain') == dom]
        if per:
            mine = ids_of(d, per)
            rows = [r for r in rows if r.get('persona') is None or r.get('persona') in mine]
        else:
            rows = [r for r in rows if not r.get('persona')]
        print(lessons_md(rows), end='')
    elif cmd == 'persona':
        pid = rest[0]
        p = next((x for x in load(d, 'personas') if x['id'] == pid), None)
        if not p:
            sys.exit(f'no persona {pid} in {d}/personas')
        print(f"# {p['name']}\n\n{p.get('role', '').strip()}\n")
        if p.get('looksFor'):
            print(f"## What to look for\n\n{p['looksFor'].strip()}\n")
        if p.get('mergedInto'):
            print(f"(merged into {p['mergedInto']}; read that persona instead)\n")
        ids = ids_of(d, pid)
        mine = [r for r in active(load(d, 'lessons')) if r.get('persona') in ids]
        if mine:
            print("## What Mike wants (learned)\n")
            print(lessons_md(mine, '###'))
        log = sorted((x for x in load(d, 'log') if x.get('persona') in ids), key=lambda x: x.get('at', ''))
        if log:
            print("## Log\n")
            for x in log:
                print(f"- {x.get('at', '')}: {x['text']}")
    elif cmd == 'misses':
        per = opt(rest, '--persona')
        ids = ids_of(d, per) if per else None
        for e in load(d, 'examples'):
            if e.get('persona') == 'approved' and e.get('verdict') != 'approved' and (not per or e.get('personaId') in ids):
                print(f"- {e.get('date')} {e['id']} [{e.get('kind')}] persona said: {e.get('personaSaid') or '-'} | Mike: {e.get('words')}")
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])

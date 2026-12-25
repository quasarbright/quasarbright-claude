#!/usr/bin/env python3
"""PreToolUse check on posts to Mike: a build link, picture or clip needs a review record.

A record is a small text file in /mnt/project-files/review/records/, one "name: value" per line:

    for: 42433dc aot/art-5          the commit and/or picture folders it covers
    ux-review: done at 42433dc
    playtest: skipped: only sounds changed
    mark: done at 42433dc           one line per persona with a brief in personas/
    findings: none open             or "question for Mike: ..."

A step is done at something the record covers, so a review made before the last fix doesn't count.
Each build or folder stops a post STOPS times per session, then goes through, because some links
aren't builds this project made. Exit code 2 blocks the call and shows stderr to Claude. Anything
unexpected lets the post through.
"""
import glob, json, os, re, subprocess, sys, tempfile, time

FILES = '/mnt/project-files'
STOPS = 1
LINK = re.compile(r'https?://quasarbright\.github\.io/([\w.-]+)(?:/([\w.-]+))?', re.I)
MEDIA = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.mp4', '.webm', '.mov')
CANVAS = re.compile(r'claude\.ai/artifact/\S+#artboard-')


def head(repo):
    """The commit on master, or '' when it can't be read."""
    run = subprocess.run(['git', 'ls-remote', 'https://github.com/quasarbright/%s.git' % repo, 'refs/heads/master'],
                         capture_output=True, text=True, timeout=8, env=dict(os.environ, GIT_TERMINAL_PROMPT='0'))
    return run.stdout.split('\t')[0].strip()


def records():
    out = []
    for path in glob.glob(FILES + '/review/records/*.md'):
        with open(path, encoding='utf-8', errors='replace') as fh:
            rec = {k.lower(): v.strip() for k, v in re.findall(r'(?m)^[-*\s]*([\w -]+?):[ \t]*(.*)$', fh.read())}
        rec['covers'] = rec.get('for', '').replace(',', ' ').split()
        rec['time'] = os.path.getmtime(path)
        out.append(rec)
    return sorted(out, key=lambda r: -r['time'])


def same(a, b):
    """Equal names, or one commit id shortened."""
    a, b = a.strip('/`').lower(), b.strip('/`').lower()
    hexes = all(re.fullmatch(r'[0-9a-f]{7,40}', x) for x in (a, b))
    return a == b or (hexes and (a.startswith(b) or b.startswith(a)))


def wanted(call):
    """What this post shows, as (name, test on a record)."""
    text = call.get('text') or ''
    outputs = [o for o in call.get('attached_outputs') or [] if isinstance(o, dict)]
    text += ' ' + ' '.join(str(o.get('ref', '')) for o in outputs if o.get('kind') == 'link')
    items = {}
    for repo, sub in LINK.findall(text):
        if repo == 'sketches':     # everyone pushes there, so go by the sketch's name and a recent record
            if sub and sub != 'shared':
                items['sketches/' + sub] = lambda r, n=sub: r['time'] > time.time() - 86400 and any(
                    same(c, n) or same(c, 'sketches/' + n) for c in r['covers'])
        else:
            commit = head(repo)
            if commit:
                items['%s at %s' % (repo, commit[:7])] = lambda r, c=commit: any(same(x, c) for x in r['covers'])
    for out in outputs:
        ref = str(out.get('ref', ''))
        if out.get('kind') == 'file' and ref.lower().endswith(MEDIA):
            folder = os.path.relpath(os.path.dirname(ref), FILES)
            items['pictures in ' + folder] = lambda r, f=folder: any(same(c, f) for c in r['covers'])
    return items, any(n.startswith('pictures in ') for n in items) and not CANVAS.search(text)


def gaps(rec):
    team = sorted(os.path.basename(p)[:-3].lower() for p in glob.glob(FILES + '/personas/*.md'))
    out = []
    for step in ['ux-review', 'playtest'] + team:
        value = rec.get(step, '')
        done = re.match(r'done at (\S+)', value, re.I)
        if done and any(same(done.group(1).rstrip('.,;'), c) for c in rec['covers']):
            continue
        if re.match(r'skipped:\s*\S+(\s+\S+){2,}', value, re.I):
            continue
        out.append('%s: %s' % (step, '"%s" is older than what the record covers' % value if done
                               else 'no "done at <commit>" or "skipped: <reason>"'))
    if not re.match(r'none\b|question for mike:\s*\S', rec.get('findings', ''), re.I):
        out.append('findings: some are open, or the line is missing')
    return out


def check(call):
    items, no_canvas = wanted(call['tool_input'])
    if not items or not os.path.isdir(FILES):
        return None
    have, problems, keys = records(), [], []
    for name, covers in items.items():
        rec = next((r for r in have if covers(r)), None)
        missing = ['no review record covers it'] if rec is None else gaps(rec)
        if missing:
            keys.append(name)
            problems += ['- %s: %s' % (name, m) for m in missing]
    if no_canvas:
        keys.append('canvas ' + ' '.join(sorted(items)))
        problems.append('- the pictures have no link to their row on the review canvas (review-page skill)')
    store = os.path.join(tempfile.gettempdir(), 'qb-review-' + re.sub(r'\W', '', call.get('session_id', '')))
    stopped = json.load(open(store)) if os.path.exists(store) else {}
    if not any(stopped.get(k, 0) < STOPS for k in keys):
        return None
    for k in keys:
        stopped[k] = stopped.get(k, 0) + 1
    with open(store, 'w') as fh:
        json.dump(stopped, fh)
    return '\n'.join(['Not sent. This post shows Mike work whose reviews are not on record:'] + problems + [
        'Do the missing steps, or write why each was skipped, in %s/review/records/<name>.md:' % FILES,
        'for: <commit and/or picture folder>', 'ux-review: done at <commit> | skipped: <reason>',
        'playtest: (same)', '<each persona>: (same)', 'findings: none open | question for Mike: <question>',
        'Only write "done" for a review that really ran on that version. If this link or picture is not '
        'work from this project, send the post again: each one stops you %s.' % (
            'once' if STOPS == 1 else '%d times' % STOPS)])


def main():
    try:
        problem = check(json.load(sys.stdin))
    except Exception:
        return 0
    if problem:
        print(problem, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""PreToolUse checks for the steps that get skipped when a session only has reminders.

1. Pushing a web project: stops the first push of a session once if the session never opened the
   skills a push needs. Running the same push again goes through.
2. Posting an .html file to Mike in a project: always stopped. Mike plays builds as a link.

Exit code 2 blocks the call and shows stderr to Claude. Anything unexpected lets the call through.
"""
import json, os, re, subprocess, sys, tempfile

NEEDED = {
    'deploy': 'a push may go live: read its "After deploy" steps',
    'ux-review': 'a fresh reviewer looks at visible changes before Mike does',
}
PUSH = re.compile(r'(?:^|[;&|\n(]\s*)git\b[^;&|\n]*\spush\b')


def opened(transcript):
    """Names of quasarbright skills this session loaded or whose SKILL.md it read."""
    names = set()
    with open(transcript, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if '"tool_use"' not in line:
                continue
            try:
                content = (json.loads(line).get('message') or {}).get('content')
            except ValueError:
                continue
            for part in content if isinstance(content, list) else []:
                if isinstance(part, dict) and part.get('type') == 'tool_use':
                    text = json.dumps(part.get('input') or {})
                    names.update(re.findall(r'"skill": "quasarbright:([\w-]+)"', text))
                    names.update(re.findall(r'skills/([\w-]+)/SKILL\.md', text))
    return names


def check_push(call):
    command = call['tool_input'].get('command', '')
    if not PUSH.search(command):
        return None
    folder = call.get('cwd') or os.getcwd()
    moved = re.match(r'\s*cd\s+("[^"]+"|\S+)', command)
    if moved:
        folder = os.path.join(folder, os.path.expanduser(moved.group(1).strip('"')))
    root = subprocess.run(['git', '-C', folder, 'rev-parse', '--show-toplevel'],
                          capture_output=True, text=True, timeout=5).stdout.strip()
    if not root or not os.path.exists(os.path.join(root, 'index.html')):
        return None
    have = opened(call['transcript_path'])
    missing = [n for n in NEEDED if n not in have]
    if not missing:
        return None
    marker = os.path.join(tempfile.gettempdir(), 'qb-push-%s-%s' % (
        re.sub(r'\W', '', call.get('session_id', '')), os.path.basename(root)))
    if os.path.exists(marker):
        return None
    open(marker, 'w').close()
    lines = ['This session is about to push %s without opening:' % os.path.basename(root)]
    lines += ['- quasarbright:%s (%s)' % (n, NEEDED[n]) for n in missing]
    if 'make-game' not in have:
        lines.append('- quasarbright:make-game, if this is a game')
    lines.append('Open the ones that apply and do their steps, then push. If none apply (nothing visible '
                 'changed, or another thread runs them), push again: this check stops you once.')
    return '\n'.join(lines)


def check_post(call):
    outputs = call['tool_input'].get('attached_outputs') or []
    if any(str(o.get('ref', '')).lower().split('?')[0].endswith(('.html', '.htm'))
           for o in outputs if isinstance(o, dict) and o.get('kind') == 'file'):
        return ("Don't send Mike an HTML file. Mike plays builds as a GitHub Pages link: use "
                'quasarbright:deploy, and ask for the go-ahead first if this project is not on Pages yet.')
    return None


def main():
    try:
        call = json.load(sys.stdin)
        check = check_push if call.get('tool_name') == 'Bash' else check_post
        problem = check(call)
    except Exception:
        return 0
    if problem:
        print(problem, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())

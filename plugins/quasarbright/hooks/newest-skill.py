#!/usr/bin/env python3
"""PostToolUse on Skill: when a quasarbright skill was loaded from an installed copy that is behind
the one fetched from GitHub at session start, point Claude at the newer file. Never blocks."""
import json, os, re, subprocess, sys


def main():
    call = json.load(sys.stdin)
    name = (call.get('tool_input') or {}).get('skill') or ''
    m = re.fullmatch(r'quasarbright:([\w-]+)', name)
    if not m:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    installed = os.environ.get('CLAUDE_PLUGIN_ROOT') or os.path.dirname(here)
    newest = subprocess.run(['bash', os.path.join(here, 'latest.sh')], capture_output=True, text=True, timeout=5).stdout
    new, old = (os.path.join(r, 'skills', m.group(1), 'SKILL.md') for r in (newest, installed))
    if not newest or not os.path.isfile(new) or os.path.realpath(new) == os.path.realpath(old):
        return
    with open(new, 'rb') as a, open(old, 'rb') as b:
        if a.read() == b.read():
            return
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext':
        f'The {name} text you just loaded is an older copy. Read {new} now and follow that one. '
        f'Its scripts are next to it.'}}))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass

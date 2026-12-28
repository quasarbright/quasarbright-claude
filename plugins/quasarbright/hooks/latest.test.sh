#!/usr/bin/env bash
# bash hooks/latest.test.sh   Runs the start hook against made-up copies; needs no network.
here="$(cd "$(dirname "$0")" && pwd)"; t="$(mktemp -d)"; fails=0
check() { if [[ "$2" == *"$3"* ]]; then echo "ok   $1"; else echo "FAIL $1: wanted '$3', got: $2"; fails=1; fi; }
copy() { # folder version text
  mkdir -p "$1/.claude-plugin" "$1/docs" "$1/hooks" "$1/skills/a"; printf '{"version": "%s"}' "$2" > "$1/.claude-plugin/plugin.json"
  echo "$3" > "$1/docs/CLAUDE.md"; echo "skill $3" > "$1/skills/a/SKILL.md"; cp "$here"/{latest.sh,session-start.sh,newest-skill.py} "$1/hooks/"
}
pack() { copy "$t/src/repo/plugins/quasarbright" "$1" "$2"; mkdir -p "$t/src/repo/plugins/quasarbright/skills/fresh"
  printf -- '---\ndescription: Brand new.\n---\n' > "$t/src/repo/plugins/quasarbright/skills/fresh/SKILL.md"; tar -czf "$t/repo.tgz" -C "$t/src" repo; }
start() { CLAUDE_PLUGIN_ROOT="$t/inst" QB_CACHE="$t/$1" QB_URL="$2" bash "$t/inst/hooks/session-start.sh" --about docs/CLAUDE.md; }
skill() { echo '{"tool_input":{"skill":"quasarbright:a"}}' | CLAUDE_PLUGIN_ROOT="$t/inst" QB_CACHE="$t/$1" python3 -I "$t/inst/hooks/newest-skill.py"; }
copy "$t/inst" 0.9.0 OLD; pack 0.10.0 NEW; good="file://$t/repo.tgz"

out="$(start c1 "$good")"; check 'newer copy loads' "$out" NEW; check 'says the version' "$out" '0.10.0, fetched'; check 'lists a new skill' "$out" 'fresh. Brand new.'
check 'skill use points at the newer file' "$(skill c1)" 'older copy'
out="$(start c2 file:///nope)"; check 'no network: installed copy' "$out" OLD; check 'no network: says so' "$out" '0.9.0, from the installed'
check 'no network: skill hook stays quiet' "[$(skill c2)]" '[]'
rm "$t/c1/checked"; check 'no network later: last good download' "$(start c1 file:///nope)" NEW
echo junk > "$t/bad.tgz"; check 'broken download: installed copy' "$(start c3 "file://$t/bad.tgz")" OLD
copy "$t/inst" 0.11.0 NEWEST; check 'installed copy ahead: it wins' "$(start c1 "$good")" NEWEST
copy "$t/inst" 0.9.0 OLD
for i in 1 2 3 4 5 6 7; do start c4 "$good" > "$t/par$i" & done; wait
check 'seven hooks at once all get it' "$(grep -l NEW "$t"/par* | wc -l | tr -d ' ')" 7
check 'and share one download' "$(ls -d "$t"/c4/copy-* | wc -l | tr -d ' ')" 1
rm -rf "$t"; exit $fails

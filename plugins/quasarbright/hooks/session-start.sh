#!/usr/bin/env bash
# Prints the given plugin files (paths relative to the plugin root) from the newest copy: a fresh
# download from GitHub, or the installed copy when that fails (latest.sh). `--about` first prints
# which version loaded and where its skills are. Claude Code adds SessionStart output to the session
# context, but only up to about 10,000 characters per hook before it swaps the output for a short
# preview plus a file, so hooks.json splits the files across several hooks.
. "$(cd "$(dirname "$0")" && pwd)/latest.sh"
qb_refresh
root="$(qb_latest)"

if [ "$1" = "--about" ]; then
  shift
  have="$(qb_version "$installed")"; now="$(qb_version "$root")"
  if [ "$root" = "$installed" ]; then
    printf 'quasarbright plugin %s, from the installed copy (no newer copy from GitHub).\n' "$have"
  else
    printf 'quasarbright plugin %s, fetched from GitHub. The installed copy is %s.\n' "$now" "$have"
    if [ "$have" != "$now" ]; then
      printf 'The Skill tool still loads the installed copy, so whenever you use a quasarbright skill, read\n%s/skills/<name>/SKILL.md and follow that one.\n' "$root"
      for d in "$root"/skills/*/; do
        n="$(basename "$d")"
        [ -f "$installed/skills/$n/SKILL.md" ] || printf -- '- New skill, not in the Skill tool yet: %s. %s\n' "$n" \
          "$(sed -n 's/^description: *//p' "$d/SKILL.md" | head -1 | cut -c1-300)"
      done
    fi
  fi
fi

for rel in "$@"; do
  f="$root/$rel"
  [ -f "$f" ] || f="$installed/$rel"
  [ -f "$f" ] || continue
  printf '\n<!-- quasarbright plugin: %s (full path %s) -->\n' "$rel" "$f"
  cat "$f"
done
exit 0

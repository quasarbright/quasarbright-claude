#!/usr/bin/env bash
# Finds the newest copy of this plugin and prints its folder. Sourced by session-start.sh, run by
# newest-skill.py. The installed copy only changes when claude.ai re-syncs it, which can be days
# late, so every session start downloads master from GitHub (public, about 160 KB) into a cache.
# Anything that goes wrong falls back: last good download, then the installed copy.
# Works on macOS (no `timeout`, no `flock`). Only text files are used from the download.
installed="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
cache="${QB_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/quasarbright-plugin}"
url="${QB_URL:-https://codeload.github.com/quasarbright/quasarbright-claude/tar.gz/refs/heads/master}"
fresh_for=60      # seconds; the start hooks run in parallel and share one download

qb_version() { sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$1/.claude-plugin/plugin.json" 2>/dev/null | head -1; }

qb_older() { # true when version $1 is older than $2
  awk -v a="$1" -v b="$2" 'BEGIN { split(a, x, "."); split(b, y, ".");
    for (i = 1; i <= 3; i++) if (x[i]+0 != y[i]+0) exit !(x[i]+0 < y[i]+0); exit 1 }'
}

qb_checked_recently() {
  local at; at=$(cat "$cache/checked" 2>/dev/null) || return 1
  [ -n "$at" ] && [ $(( $(date +%s) - at )) -lt "$fresh_for" ]
}

qb_download() {
  local new="$cache/copy-$(date +%s)-$$"
  mkdir -p "$new" || return 1
  if curl -fsSL --connect-timeout 3 -m 6 "$url" -o "$new.tgz" 2>/dev/null \
     && tar -xzf "$new.tgz" -C "$new" --strip-components=1 2>/dev/null \
     && [ -n "$(qb_version "$new/plugins/quasarbright")" ] \
     && [ -s "$new/plugins/quasarbright/docs/CLAUDE.md" ]; then
    printf '%s' "$new/plugins/quasarbright" > "$cache/current.$$" && mv -f "$cache/current.$$" "$cache/current"
    # Copies older than a day go; a running session may still be reading a recent one.
    find "$cache" -maxdepth 1 -name 'copy-*' -mmin +1440 ! -path "$new" -exec rm -rf {} + 2>/dev/null
  else
    rm -rf "$new"
  fi
  rm -f "$new.tgz"
}

qb_refresh() {
  mkdir -p "$cache" 2>/dev/null || return
  qb_checked_recently && return
  local lock="$cache/lock" tries=0
  find "$cache" -maxdepth 1 -name lock -mmin +1 -exec rmdir {} \; 2>/dev/null
  if mkdir "$lock" 2>/dev/null; then
    qb_checked_recently || qb_download
    date +%s > "$cache/checked"      # after a failure too, so parallel hooks don't each wait
    rmdir "$lock" 2>/dev/null
  else
    while [ -d "$lock" ] && [ $tries -lt 35 ]; do sleep 0.2; tries=$((tries + 1)); done
  fi
}

qb_latest() {
  local got; got=$(cat "$cache/current" 2>/dev/null)
  if [ -n "$got" ] && [ -d "$got" ] && ! qb_older "$(qb_version "$got")" "$(qb_version "$installed")"; then
    printf '%s' "$got"
  else
    printf '%s' "$installed"
  fi
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then qb_latest; fi

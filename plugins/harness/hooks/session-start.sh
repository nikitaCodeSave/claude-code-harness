#!/usr/bin/env bash
# SessionStart hook of the harness plugin (startup, clear, compact).
#
# Supplies flow.md as hookSpecificOutput.additionalContext when a CLAUDE.md on the way from the
# session's directory up to the repository root carries the kit's marker: a line that is exactly
# `<!-- harness -->`. A marker above the repository root does not count.
# Silent (no output, exit 0) without the marker, and while that CLAUDE.md still carries the
# copied kit block of the old template (a `## How we work` or `## Project knowledge` section):
# the project is not translated yet, and two versions of the flow must not meet in one context.
#
# The output is static — no time, session or git state — so every run is byte-identical.

marker='<!-- harness -->'
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd) || exit 0
dir=$(cd "${CLAUDE_PROJECT_DIR:-$PWD}" 2>/dev/null && pwd -P) || exit 0

marked=
while :; do
  if [ -f "$dir/CLAUDE.md" ] && tr -d '\r' < "$dir/CLAUDE.md" | grep -qxF -- "$marker"; then
    marked="$dir/CLAUDE.md"
    break
  fi
  [ -e "$dir/.git" ] && break      # the repository root: the search ends here
  [ "$dir" = / ] && break
  dir=$(dirname "$dir")
done
[ -n "$marked" ] || exit 0

grep -qE '^##[[:space:]]+(How we work|Project knowledge)[[:space:]]*$' "$marked" && exit 0

text=$(cat "$here/flow.md") || exit 0
text=${text//\\/\\\\}
text=${text//\"/\\\"}
text=${text//$'\t'/\\t}
text=${text//$'\r'/}
text=${text//$'\n'/\\n}
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$text"

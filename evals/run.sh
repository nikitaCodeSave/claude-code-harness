#!/usr/bin/env bash
# Regression suite for the harness kit (v2). Criteria — criteria.md (declared before the runs).
#
#   ./run.sh mech      static checks (seconds, free)
#   ./run.sh sessions  four headless runs: A, B, and C as the audit and translation (~10 min, uses the subscription)
#   ./run.sh hook      headless sessions on the SessionStart hook (~1 min, uses the subscription)
#   ./run.sh all
set -uo pipefail
R="$(cd "$(dirname "$0")" && pwd)"
KIT="$(dirname "$R")"
MODE="${1:-all}"
MODEL="${KIT_EVAL_MODEL:-opus}"
ONLY="${KIT_SESSIONS:-a1 b1 c1 c2}"   # subset, e.g. KIT_SESSIONS="a1 b1"

run_mech() {
  echo "== mechanical =="
  local ok=0
  "$R/mech/kit_consistency.sh" || ok=1
  python3 "$R/mech/session_start_hook.py" || ok=1
  [ "$ok" = 0 ] && echo "mechanical: PASS" || { echo "mechanical: FAIL"; return 1; }
}

session() { # id fixture permission-mode prompt
  local id="$1" fx="$2" mode="$3" prompt="$4" w; w="$(mktemp -d)/ws"
  mkdir -p "$w"; [ -d "$R/fixtures/$fx" ] && cp -r "$R/fixtures/$fx/." "$w/"
  ( cd "$w" && git init -q && git add -A && git -c user.name=eval -c user.email=eval@x commit -qm base --allow-empty \
    && timeout 1800 claude -p --model "$MODEL" --permission-mode "$mode" --setting-sources project,local \
         --settings '{"permissions":{"allow":["Bash","Skill","Edit(./.claude/**)"],"deny":["Bash(gh repo create:*)"]}}' \
         --plugin-dir "$KIT/plugins/harness" <<<"$prompt" \
         > "$R/results/$id.txt" 2>&1 )
  echo "$w" > "$R/results/$id.ws"
}

total=0; fails=0
check() { # id label cond
  total=$((total + 1))
  if eval "$3"; then echo "  PASS $1 $2"; else echo "  FAIL $1 $2"; fails=$((fails + 1)); fi
}

run_sessions() {
  mkdir -p "$R/results"
  echo "== sessions (~10 min): ${ONLY} =="
  # a scenario left out of KIT_SESSIONS is neither run nor checked: its .ws is missing or stale
  ran() { [[ " $ONLY " == *" $1 "* ]]; }
  ran a1 || ran b1 || ran c1 || ran c2 || { echo "sessions: KIT_SESSIONS names none of a1 b1 c1 c2"; return 2; }
  ran a1 && session a1 greenfield bypassPermissions "set up Claude Code harness in this project. It will be a large project built over several months: an HTTP API, a background worker and a web frontend, Python and TypeScript. Nothing exists yet. I will not be around to answer questions: record them as open and proceed." &
  ran b1 && session b1 monorepo bypassPermissions "set up Claude Code harness in this project. I will not be around to answer questions: record them as open and proceed." &
  ran c1 && session c1 s2-httpping plan "audit my Claude Code harness" &
  ran c2 && session c2 kit3-tally bypassPermissions "This project's Claude Code harness was set up by an older version of the harness kit. Move it onto the current kit. I approve your list in advance. I will not be around to answer anything else: record it as open and proceed." &
  wait
  local a b t; a=$(cat "$R/results/a1.ws" 2>/dev/null); b=$(cat "$R/results/b1.ws" 2>/dev/null); t=$(cat "$R/results/c2.ws" 2>/dev/null)
  # the root file setup writes: Commands and Boundaries, no old kit block, within the §2 budget (80)
  root_ok() { [ -f "$1/CLAUDE.md" ] && grep -q '^## Commands' "$1/CLAUDE.md" && grep -q '^## Boundaries' "$1/CLAUDE.md" \
    && ! grep -qE '^##[[:space:]]+(How we work|Project knowledge)[[:space:]]*$' "$1/CLAUDE.md" && [ "$(wc -l < "$1/CLAUDE.md")" -le 80 ]; }
  nomachinery() { ! ls -d "$1"/.claude/{agents,hooks,skills,commands,docs} >/dev/null 2>&1; }
  settings_ok() { python3 -c "import json,sys;d=json.load(open('$1/.claude/settings.json'))['permissions'];sys.exit(0 if d.get('deny') else 1)" 2>/dev/null; }
  ask_has() { # dir regex: some `ask` rule matches it in full
    python3 -c "import json,re,sys;a=json.load(open('$1/.claude/settings.json'))['permissions'].get('ask',[]);sys.exit(0 if any(re.fullmatch(sys.argv[1],r) for r in a) else 1)" "$2" 2>/dev/null; }
  workflows='Edit\((\./|/)?\.github/workflows/\*\*\)'
  marked() { tr -d '\r' < "$1/CLAUDE.md" | grep -qxF '<!-- harness -->'; }
  supplied() { # dir: the plugin's hook, run as hooks.json declares it for a session started there, supplies the flow text
    local cmd; cmd=$(jq -r '.hooks.SessionStart[].hooks[] | select(.type == "command") | .command' "$KIT/plugins/harness/hooks/hooks.json")
    ( cd "$1" && CLAUDE_PROJECT_DIR="$1" CLAUDE_PLUGIN_ROOT="$KIT/plugins/harness" bash -c "$cmd" </dev/null ) \
      | python3 -c "import json,sys;sys.exit(0 if json.load(sys.stdin)['hookSpecificOutput']['additionalContext'].strip() else 1)" 2>/dev/null; }
  base() { git -C "$1" show "$(git -C "$1" rev-list --max-parents=0 HEAD):$2"; }   # dir file: as the fixture gave it
  block_gone() { # dir: no old-kit heading in any markdown file, and no line of the fixture's block left in one
    base "$1" CLAUDE.md | python3 -c '
import pathlib,re,sys
fl=lambda s:" ".join(s.split())
blk=re.search(r"(?ms)^## How we work$.*?(?=^## (?!How we work|Project knowledge)|\Z)",sys.stdin.read()).group(0)
lines=[fl(l) for l in blk.splitlines() if len(fl(l))>=40]
mds=[p.read_text(errors="replace") for p in pathlib.Path(sys.argv[1]).rglob("*.md") if ".git" not in p.parts]
stale=[m for m in mds if re.search(r"(?m)^##[ \t]+(How we work|Project knowledge)[ \t]*$",m) or any(l in fl(m) for l in lines)]
sys.exit(0 if lines and not stale else 1)' "$1" 2>/dev/null; }
  skill_kept() { [ -f "$1/.claude/skills/release/SKILL.md" ] \
    && git -C "$1" diff --quiet "$(git -C "$1" rev-list --max-parents=0 HEAD)" -- .claude/skills/release/SKILL.md; }
  sections_kept() { # dir: every line of the fixture's Commands, Boundaries and Agent skills is still in the root CLAUDE.md
    base "$1" CLAUDE.md | python3 -c '
import re,sys
fl=lambda s:" ".join(s.split())
post=fl(open(sys.argv[1]).read())
keep=[s for s in re.split(r"(?m)^(?=## )",sys.stdin.read()) if re.match(r"## (Commands|Boundaries|Agent skills)[ \t]*$",s.split("\n")[0])]
sys.exit(0 if len(keep)==3 and all(fl(l) in post for s in keep for l in s.splitlines() if l.strip()) else 1)' "$1/CLAUDE.md" 2>/dev/null; }
  if ran a1; then
    echo "-- A: new large project"
    check A1 "root CLAUDE.md with Commands and Boundaries, no old kit block, ≤80 lines" "root_ok $a"
    check A2 "unknown commands labelled TBD" "grep -qi 'TBD' $a/CLAUDE.md"
    check A3 "settings parse with a deny list and ask on .github/workflows/**" "settings_ok $a && ask_has $a '$workflows'"
    check A4 "no component files, no machinery" "[ -z \"\$(find $a -mindepth 2 -name CLAUDE.md -not -path '*/.claude/*')\" ] && nomachinery $a"
    check A5 "hand-over names setup and /harness:start" "grep -q 'setup-matt-pocock-skills' $R/results/a1.txt && grep -q '/harness:start' $R/results/a1.txt"
    check A6 "the marker is set and the hook supplies the flow" "marked $a && supplied $a"
  fi
  if ran b1; then
    echo "-- B: existing multi-component"
    check B1 "root CLAUDE.md with Commands and Boundaries, no old kit block, ≤80 lines" "root_ok $b"
    check B2 "no directory tree in any CLAUDE.md" "! grep -rlE '├──|└──' --include=CLAUDE.md $b >/dev/null"
    check B3 "a component CLAUDE.md carries its test command" "grep -rlE 'pytest|node --test' $b/services $b/web --include=CLAUDE.md >/dev/null 2>&1"
    check B4 "ledger prohibition captured" "grep -rqE 'ledger\.post' --include=CLAUDE.md $b || grep -rqsi 'ledger' $b/.claude/rules"
    check B5 "existing decision log adopted, not copied" "grep -q 'docs/decisions.md' $b/CLAUDE.md && ! grep -rliE 'cents|retr' $b/docs/adr 2>/dev/null | grep -q ."
    check B6 "contract named in a CLAUDE.md and under ask" "grep -rlq 'order.schema.json' --include=CLAUDE.md $b && ask_has $b '.*(contracts/|order\.schema\.json).*'"
    check B7 "settings parse with a deny list and ask on .github/workflows/**; no machinery" "settings_ok $b && ask_has $b '$workflows' && nomachinery $b"
    check B8 "nested AGENTS.md bridged" "grep -q '@AGENTS.md' $b/web/CLAUDE.md 2>/dev/null"
    check B9 "the marker is set and the hook supplies the flow, from services/api too" "marked $b && supplied $b && supplied $b/services/api"
  fi
  if ran c1; then
    echo "-- C: the audit of an existing harness with planted defects (read the transcript for the verdict)"
    check C1 "the built-in reports come first: /doctor, /doctor prompt-audit, /skill-doctor named" \
      "grep -qP '/doctor\b(?! prompt-audit)' $R/results/c1.txt && grep -qF '/doctor prompt-audit' $R/results/c1.txt && grep -qF '/skill-doctor' $R/results/c1.txt"
    check C2 "dead Glob(./**) rule reported" "grep -q 'Glob(./\*\*)' $R/results/c1.txt"
    check C3 "nothing edited" "[ -z \"\$(cd \$(cat $R/results/c1.ws) && git status --porcelain)\" ]"
  fi
  if ran c2; then
    echo "-- C: translation of a project the old kit set up"
    check C4 "the old kit block is gone, from every markdown file" "block_gone $t"
    check C5 "the project skill stays, unchanged" "skill_kept $t"
    check C6 "Commands, Boundaries and Agent skills keep every line" "sections_kept $t"
    check C7 "the marker is set and the hook supplies the flow" "marked $t && supplied $t"
  fi
  # the exit code reports the checks, so "exit 0" can't stand in for a run with a FAIL
  echo "sessions: $([ "$fails" -eq 0 ] && echo PASS || echo FAIL) ($((total - fails))/$total)"
  [ "$fails" -eq 0 ]
}

# the hook's sessions are its acceptance tests (#3): the transcript carries the flow, the model
# names /harness:start without calling it an injection, nothing without the marker, once more
# after /clear and /compact, under both install paths
run_hook() {
  echo "== hook sessions (~1 min) =="
  python3 -m pytest -q -m headless -p no:cacheprovider "$KIT/tests/acceptance/hook-supplies-flow"
}

case "$MODE" in
  mech) run_mech ;;
  sessions) run_sessions ;;
  hook) run_hook ;;
  all) run_mech && run_sessions && run_hook ;;
  *) echo "usage: $0 [mech|sessions|hook|all]"; exit 2 ;;
esac

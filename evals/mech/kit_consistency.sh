#!/usr/bin/env bash
# Static consistency of the kit (v2). Run from anywhere; exit 0 = all PASS.
K="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$K"; fail=0
say() { if [ "$2" = 0 ]; then echo "  PASS $1"; else echo "  FAIL $1"; fail=1; fi }

echo "M1 — every json block and template parses"
bad=$(python3 - <<'PY'
import json,re,pathlib
b=0
for p in pathlib.Path('plugins').rglob('*.md'):
    for m in re.finditer(r'```json\n(.*?)```', p.read_text(), re.S):
        try: json.loads(m.group(1))
        except Exception: b+=1
for p in pathlib.Path('plugins/harness/skills/harness/templates').glob('*.json'):
    try: json.loads(p.read_text())
    except Exception: b+=1
print(b)
PY
)
say "json parses (bad=$bad)" $([ "$bad" = 0 ]; echo $?)

echo "M2 — links resolve, marketplace lists exactly the plugins on disk and carries no version"
miss=$(python3 - <<'PY'
import re,pathlib
ANCHORED=re.compile(r'`((?:templates|skills|hooks|bin|scripts)/[\w/\-.]+\.(?:md|py|sh|json))`')
RELLINK=re.compile(r'\]\((\.\./)?([\w/\-.]+\.md)\)')
for root in sorted(pathlib.Path('plugins').iterdir()):
    if not root.is_dir(): continue
    for p in sorted(root.rglob('*.md')):
        if 'templates' in p.parts: continue   # templates hold placeholders for the target repo
        t=p.read_text()
        for x in ANCHORED.finditer(t):
            if not ((p.parent/x.group(1)).exists() or (root/x.group(1)).exists()): print(f"{p}: {x.group(1)}")
        for x in RELLINK.finditer(t):
            if not (p.parent/(x.group(1) or '')/x.group(2)).resolve().exists(): print(f"{p}: {x.group(2)}")
PY
)
[ -n "$miss" ] && echo "$miss" | sed 's/^/    /'
say "no broken internal links" $([ -z "$miss" ]; echo $?)
listed=$(jq -r '.plugins[].source' .claude-plugin/marketplace.json | sed 's|^\./||' | sort)
ondisk=$(for d in plugins/*/; do [ -f "$d.claude-plugin/plugin.json" ] && echo "${d%/}"; done | sort)
[ "$listed" != "$ondisk" ] && diff <(echo "$listed") <(echo "$ondisk") | sed 's/^/    /'
say "marketplace sources = plugin dirs with a manifest" $([ "$listed" = "$ondisk" ]; echo $?)
say "marketplace entries carry no version" $([ "$(jq '[.plugins[]|select(has("version"))]|length' .claude-plugin/marketplace.json)" = 0 ]; echo $?)

echo "M3 — SKILL.md names every template, and every named template exists"
orphan=$(python3 - <<'PY'
import pathlib
root=pathlib.Path('plugins/harness/skills/harness'); skill=(root/'SKILL.md').read_text()
for f in sorted(root.glob('templates/*')):
    if f.relative_to(root).as_posix() not in skill: print(f.relative_to(root))
PY
)
[ -n "$orphan" ] && echo "$orphan" | sed 's/^/    /'
say "no orphan templates" $([ -z "$orphan" ]; echo $?)

echo "M4 — budgets and required sections; the root template carries the marker and no flow"
t=plugins/harness/skills/harness/templates/CLAUDE.md
say "root template ≤ 30 lines ($(wc -l < $t))" $([ "$(wc -l < $t)" -le 30 ]; echo $?)
for h in "Commands" "Boundaries"; do
  say "root template has '## $h'" $(grep -q "^## $h" $t; echo $?)
done
say "root template has the marker line '<!-- harness -->'" $(tr -d '\r' < $t | grep -qxF -- '<!-- harness -->'; echo $?)
# the hook stays silent while the marked CLAUDE.md carries the old kit block, so a template that
# had either heading would leave every project it sets up without the flow
say "root template has no '## How we work' or '## Project knowledge'" \
  $(! grep -qE '^##[[:space:]]+(How we work|Project knowledge)[[:space:]]*$' $t; echo $?)
c=plugins/harness/skills/harness/templates/component-CLAUDE.md
say "component template ≤ 60 lines ($(wc -l < $c))" $([ "$(wc -l < $c)" -le 60 ]; echo $?)
say "SKILL.md ≤ 500 lines ($(wc -l < plugins/harness/skills/harness/SKILL.md))" $([ "$(wc -l < plugins/harness/skills/harness/SKILL.md)" -le 500 ]; echo $?)

echo "M5 — nothing shipped pins a Claude Code or model version"
pins=$(grep -rnE "v?2\.1\.[0-9]{3}|Opus [0-9]|Sonnet [0-9]|Haiku [0-9]|claude-(opus|sonnet|haiku)-[0-9]" plugins/harness/skills/*/SKILL.md plugins/harness/skills/harness/templates/ plugins/harness/hooks/ || true)
[ -n "$pins" ] && echo "$pins" | sed 's/^/    /'
say "no version pins in the commands, the setup skill, templates or hooks" $([ -z "$pins" ]; echo $?)

echo "M6 — the settings template carries no dead path rule"
dead=$(python3 - <<'PY'
import json,re
s=json.load(open('plugins/harness/skills/harness/templates/settings.json'))['permissions']
for k in ('allow','ask','deny'):
    for r in s.get(k,[]):
        if re.match(r'(Write|Glob|Grep|NotebookEdit|MultiEdit)\(', r): print(k, r)
PY
)
[ -n "$dead" ] && echo "$dead" | sed 's/^/    /'
say "only Read(path)/Edit(path) path forms" $([ -z "$dead" ]; echo $?)
echo "M7 — shipped instructions describe the present: no dates, versions, journal or history phrasing"
hist=$(grep -nE '20[0-9]{2}-[0-9]{2}-[0-9]{2}|\bv?[0-9]+\.[0-9]+\.[0-9]+\b|devlog|\bno longer\b|\bused to\b|\bpreviously\b|\bearlier version|\bformerly\b|\brenamed\b|\bUpgrading\b|больше не |раньше |по-прежнему' \
  plugins/harness/skills/*/SKILL.md plugins/harness/skills/harness/templates/* plugins/harness/hooks/* docs/manual.md docs/manual.ru.md README.md README.ru.md || true)
[ -n "$hist" ] && echo "$hist" | sed 's/^/    /'
say "no history or version markers (history lives in CHANGELOG.md)" $([ -z "$hist" ]; echo $?)
echo "M8 — the commands: exactly the eight, each user-invoked, and every /harness:<name> the docs mention exists"
# the eight user-invoked commands of the 4.0.0 spec (#2); adding or removing one is a change to what ships
want="bugfix build check skill start task tests wrap"
ships=$(for f in plugins/harness/skills/*/SKILL.md; do d=${f%/SKILL.md}; d=${d##*/}; [ "$d" = harness ] || echo "$d"; done | sort | xargs)
[ "$ships" != "$want" ] && printf '    ships: %s\n    want:  %s\n' "$ships" "$want"
say "the kit ships exactly eight commands: $want" $([ "$ships" = "$want" ]; echo $?)
modelinv=$(for f in plugins/harness/skills/*/SKILL.md; do [ "$f" = plugins/harness/skills/harness/SKILL.md ] && continue; grep -q '^disable-model-invocation: true' "$f" || echo "$f"; done)
[ -n "$modelinv" ] && echo "$modelinv" | sed 's/^/    /'
say "every command carries disable-model-invocation: true" $([ -z "$modelinv" ]; echo $?)
say "the setup skill stays model-invoked" $(! grep -q '^disable-model-invocation: true' plugins/harness/skills/harness/SKILL.md; echo $?)
say "no SKILL.md at the plugin root (a skills/ dir hides it)" $([ ! -f plugins/harness/SKILL.md ]; echo $?)
named=$(grep -rhoE '/harness:[a-z-]+' README.md README.ru.md docs/ plugins/harness/skills/harness/SKILL.md plugins/harness/skills/ plugins/harness/hooks/ | sort -u | sed 's#/harness:##')
missing=$(for n in $named; do [ -f "plugins/harness/skills/$n/SKILL.md" ] || echo "/harness:$n"; done)
[ -n "$missing" ] && echo "$missing" | sed 's/^/    /'
say "no mentioned command is missing" $([ -z "$missing" ]; echo $?)
echo "M9 — finished, dropped and changed work leaves no stale files, guarded; auto memory is off"
echo "     (a presence-and-order check of the guard phrases, not a reading of the rules)"
say "settings template sets autoMemoryEnabled: false" $([ "$(jq '.autoMemoryEnabled' plugins/harness/skills/harness/templates/settings.json)" = false ]; echo $?)
flat() { tr '\n' ' ' < "$1" | tr -s ' '; }   # rules wrap across lines; match them as prose
homes='a test, an ADR, the glossary or the commit message'
pk=$(sed -n '/^## Project knowledge/,$p' plugins/harness/hooks/flow.md | tr '\n' ' ' | tr -s ' ')
for k in 'closed and removed by the agent itself' 'which commits the work first' 'A fact lives in one file' \
         'superseded by NNNN' 'A changed decision is a new ADR' 'ADRs marked deprecated or superseded are skipped' 'Finished and reviewed' \
         "once every line of it lives in $homes" 'closed in the tracker' 'Work the owner explicitly drops' '"later" is not "drop"' \
         'code built only for it' 'until the owner reverses it' 'docs/research/' 'no archive folders' \
         'written when made, not at the end of the session' 'committed with the change that applies it'; do
  say "flow text Project knowledge: '$k'" $(printf '%s' "$pk" | grep -qF -- "$k"; echo $?)
done
w=$(flat plugins/harness/skills/wrap/SKILL.md)
for k in 'nothing here waits for my confirmation' 'a step under *Ask first*' 'a fact lives in one file' \
         'carried out in step 5, once the work is committed' \
         'once its review (if it needs one) is done' 'line by line' "$homes" \
         'not deleted' 'explicitly told you to drop' '"later" is not "drop"' 'any code built only for it' \
         'wontfix' 'deprecated' 'superseded by NNNN' 'then carry out the closures' \
         'commit the removals on their own' 'this step only catches the ones that weren'"'"'t'; do
  say "/harness:wrap: '$k'" $(printf '%s' "$w" | grep -qF -- "$k"; echo $?)
done
order=$(python3 - <<'PY'
t=open('plugins/harness/skills/wrap/SKILL.md').read().lower()
com=t.find('commit the work with a message'); act=t.find('carry out the closures')
print(0 if -1 not in (com,act) and com < act and t.count('carry out the closures') == 1 else 1)
PY
)
say "/harness:wrap commits the work before it carries out the closures" "$order"
s=$(flat plugins/harness/skills/start/SKILL.md)
say "/harness:start routes only reviewed or explicitly dropped work to /harness:wrap" \
  $(printf '%s' "$s" | grep -qF "explicitly dropped" && printf '%s' "$s" | grep -qF "review (if it needs one) is done"; echo $?)

echo "M11 — setup's verification probes run read-only"
probes=$(sed -n '/^## 7\. Verify/,/^## 8\./p' plugins/harness/skills/harness/SKILL.md | grep -E '^claude --print')
rw=$(printf '%s\n' "$probes" | grep -v -- '--permission-mode plan')
[ -n "$rw" ] && echo "$rw" | sed 's/^/    /'
say "§7 has its probes, and each runs with --permission-mode plan" $([ -n "$probes" ] && [ -z "$rw" ]; echo $?)
echo "M10 — every /name in shipped text is a /harness:* command, a skill of the installed mattpocock-skills or a listed built-in"
unres=$(python3 - <<'PY'
import json,os,pathlib,re
# Claude Code's own commands and bundled skills that shipped text names; each checked in the `/` menu
# before it was added. A name Claude Code drops or renames has to leave this list by hand.
BUILTIN={'clear','compact','code-review','config','doctor','init','memory','plugin','run-skill-generator','skill-doctor'}
# a /name: not part of a path, a URL, `~/x` or `${X}/x`, and not `/harness:*` or `/x.md`
NAME=re.compile(r'(?<![\w/:.~$}-])/([a-z][a-z0-9-]*(?::[a-z][a-z0-9-]*)?)(?![\w/-]|[:.][\w*])')
config=pathlib.Path(os.environ.get('CLAUDE_CONFIG_DIR') or pathlib.Path.home()/'.claude')
registry=config/'plugins'/'installed_plugins.json'
def skill_name(d):
    f=d/'SKILL.md'
    m=re.search(r'(?m)^name:\s*["\']?([\w-]+)',f.read_text().split('\n---',1)[0]) if f.is_file() else None
    return m.group(1) if m else d.name
pocock,found=set(),False
try: plugins=json.loads(registry.read_text()).get('plugins',{})
except (OSError,ValueError): plugins={}
for key,entries in plugins.items():
    if key.split('@')[0]!='mattpocock-skills': continue
    for e in entries:
        root=pathlib.Path(e.get('installPath',''))
        try: manifest=json.loads((root/'.claude-plugin'/'plugin.json').read_text())
        except (OSError,ValueError): continue
        found=True
        dirs=[root/s for s in manifest.get('skills') or []] or [p.parent for p in root.glob('skills/*/SKILL.md')]
        pocock|={skill_name(d) for d in dirs}
if not found:
    print(f"mattpocock-skills is not installed under {registry.parent}: the names it provides cannot be resolved")
commands={p.parent.name for p in pathlib.Path('plugins/harness/skills').glob('*/SKILL.md')}
def resolves(n):
    ns,_,name=n.rpartition(':')
    if ns=='harness': return name in commands
    if ns=='mattpocock-skills': return name in pocock
    return not ns and (name in pocock or name in BUILTIN)
shipped=[p for p in sorted(pathlib.Path('plugins/harness').rglob('*')) if p.is_file()]
shipped+=[pathlib.Path(p) for p in ('README.md','README.ru.md','docs/manual.md','docs/manual.ru.md')]
for p in shipped:
    for i,line in enumerate(p.read_text(errors='replace').splitlines(),1):
        for m in NAME.finditer(line):
            if not resolves(m.group(1)): print(f"/{m.group(1)} — {p}:{i}")
PY
)
[ -n "$unres" ] && echo "$unres" | sed 's/^/    /'
say "every /name resolves" $([ -z "$unres" ]; echo $?)
exit $fail

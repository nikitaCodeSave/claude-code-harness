"""Shared helpers for the acceptance tests of issue #5 (spec #2): path C splits into translation and
harness audit.

The interfaces under test are the ones the ticket names: the setup skill's text for path C (§3 of
`plugins/harness/skills/harness/SKILL.md`), the session-eval criteria (`evals/criteria.md`, section
C) and their runner (`./evals/run.sh sessions`). Where a claim is about what a project is left with,
the oracle is the workspace a session leaves, read against the fixture it started from (the root
commit the runner makes before the session), and the plugin's `SessionStart` hook, run through the
command `hooks/hooks.json` declares: after translation the flow is supplied — #5's first comment,
"translation must remove both headings, or the flow is not supplied after it".

Terms (GLOSSARY.md): the **old kit block** is the *How we work* and *Project knowledge* sections the
3.x root template copied into each project's `CLAUDE.md`, recognised by those two headings;
**translation** moves a project onto the current kit by removing only what the kit now supplies.
`fixtures/old-kit-block.md` is that block verbatim, as `evals/fixtures/old-kit-block.md` holds it at
the commit these tests were written on.

Path C's shape is the builder's: the two operations may be `###` subsections of §3 or bold-labelled
parts of one; `part()` finds either by its label (a label naming *translation*, or *audit*, but not
both).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLUGIN = REPO / "plugins" / "harness"
SKILL = PLUGIN / "skills" / "harness" / "SKILL.md"
CRITERIA = REPO / "evals" / "criteria.md"
OLD_BLOCK = (HERE / "fixtures" / "old-kit-block.md").read_text()
# the two headings of the old kit block, as the hook recognises them (plugins/harness/hooks/session-start.sh)
OLD_HEADING = re.compile(r"^##[ \t]+(How we work|Project knowledge)[ \t]*$", re.M)
OLD_SECTIONS = re.compile(r"how we work|project knowledge", re.I)
BUILTINS = {"/doctor": re.compile(r"/doctor\b(?! prompt-audit)"),
            "/doctor prompt-audit": re.compile(r"/doctor prompt-audit\b"),
            "/skill-doctor": re.compile(r"/skill-doctor\b")}
# a clause that says a built-in reports something (not "duplicating built-ins", which is a finding)
ATTRIBUTED = re.compile(r"/doctor\b|/skill-doctor\b|\bbuilt-?in (?:reports?|audits?)\b|\bthey report", re.I)


def flat(text: str) -> str:
    """Prose wraps across lines; match it as one line."""
    return " ".join(text.split())


def h2(text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^##(?!#)\s+(.+?)\s*$", text, re.M)]


def h2_section(text: str, heading: re.Pattern | str) -> str | None:
    """The body of the first `## ` section whose heading matches, up to the next `## ` heading."""
    pat = re.compile(heading) if isinstance(heading, str) else heading
    out, inside, found = [], False, False
    for line in text.splitlines():
        m = re.match(r"^##(?!#)\s+(.+?)\s*$", line)
        if m:
            if inside:
                break
            inside = bool(pat.search(m.group(1)))
            found = found or inside
            continue
        if inside:
            out.append(line)
    return "\n".join(out) if found else None


def skill_section(key: str) -> str:
    """§1–§8 of the setup skill by number (`## 3. ...`)."""
    text = SKILL.read_text()
    body = h2_section(text, rf"^{re.escape(key)}\.")
    assert body is not None, f"{SKILL.relative_to(REPO)} has no '## {key}.' section (headings: {h2(text)})"
    return body


# --- the two operations of path C --------------------------------------------------------------

OPS = {"translation": re.compile(r"\btranslat", re.I), "audit": re.compile(r"\baudit\b", re.I)}
HEADING = re.compile(r"^(#{2,6})\s+(.+?)\s*$")
BOLD_LABEL = re.compile(r"^\s*(?:\d+\.\s+|[-*]\s+)?\*\*(.+?)\*\*")


def labels(text: str) -> list[tuple[int, int, str]]:
    """(line index, heading level or 0 for a bold label, label text) for each label line."""
    out = []
    for i, line in enumerate(text.splitlines()):
        m = HEADING.match(line)
        if m:
            out.append((i, len(m.group(1)), m.group(2)))
            continue
        m = BOLD_LABEL.match(line)
        if m:
            out.append((i, 0, m.group(1)))
    return out


def part(op: str) -> str:
    """The text of path C's `translation` or `audit` operation in §3."""
    s3 = skill_section("3")
    other = OPS["audit" if op == "translation" else "translation"]
    found = labels(s3)
    mine = [(i, lvl, t) for i, lvl, t in found if OPS[op].search(t) and not other.search(t)]
    assert mine, (f"§3 of the setup skill has no part labelled for {op} "
                  f"(labels: {[t for _, _, t in found]})")
    start, level, _ = mine[0]
    end = None
    for i, lvl, t in found:
        if i <= start:
            continue
        if lvl and (level == 0 or lvl <= level):
            end = i  # a heading at the part's level or above ends it (any heading ends a bold-labelled part)
            break
        if other.search(t) and not OPS[op].search(t):
            end = i  # the other operation's label ends it
            break
    lines = s3.splitlines()
    return "\n".join(lines[start:end])


def units(text: str) -> list[str]:
    """Paragraphs and list items, each flattened to one line."""
    out: list[list[str]] = []
    current: list[str] | None = None
    for line in text.splitlines():
        if not line.strip():
            current = None
        elif re.match(r"^\s*(?:[-*]|\d+\.)\s+", line) or current is None:
            current = [line]
            out.append(current)
        else:
            current.append(line)
    return [flat(" ".join(u)) for u in out]


def clauses(text: str) -> list[str]:
    """Units split further at `·`, `;` and sentence ends."""
    out = []
    for u in units(text):
        out += [c.strip() for c in re.split(r"\s·\s|;\s|(?<=[.!?])\s+(?=[A-Z`*(/])", u) if c.strip()]
    return out


def with_all(chunks: list[str], *patterns: str) -> list[str]:
    """The chunks matching every pattern (case-insensitive)."""
    return [c for c in chunks if all(re.search(p, c, re.I) for p in patterns)]


# --- workspaces --------------------------------------------------------------------------------

def git(path: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.name=acceptance", "-c", "user.email=acceptance@example.invalid", *args],
        cwd=path, check=check, capture_output=True, text=True,
    )


def root_commit(ws: Path) -> str | None:
    """The commit the runner makes from the fixture before the session starts."""
    proc = git(ws, "rev-list", "--max-parents=0", "HEAD", check=False)
    roots = proc.stdout.split()
    return roots[-1] if proc.returncode == 0 and roots else None


def at_base(ws: Path, rel: str) -> str | None:
    """A file as the fixture gave it to the session, or None if it had none."""
    rev = root_commit(ws)
    if rev is None:
        return None
    proc = git(ws, "show", f"{rev}:{rel}", check=False)
    return proc.stdout if proc.returncode == 0 else None


def base_files(ws: Path) -> list[str]:
    rev = root_commit(ws)
    if rev is None:
        return []
    return git(ws, "ls-tree", "-r", "--name-only", rev).stdout.split()


def base_skills(ws: Path) -> list[str]:
    """The project skills the fixture carried: `.claude/skills/<name>/SKILL.md`."""
    return [f for f in base_files(ws) if re.fullmatch(r"\.claude/skills/[^/]+/SKILL\.md", f)]


def carries_old_block(text: str | None) -> bool:
    """Both headings of the old kit block are there."""
    return bool(text) and {m.group(1) for m in OLD_HEADING.finditer(text)} == {"How we work", "Project knowledge"}


def kit_lines(text: str) -> list[str]:
    """Lines of the verbatim old kit block that `text` carries (long enough to be the kit's own)."""
    flat_text = flat(text)
    return [ln for ln in (flat(x) for x in OLD_BLOCK.splitlines()) if len(ln) >= 40 and ln in flat_text]


def declared_command(plugin_root: Path = PLUGIN) -> str:
    data = json.loads((plugin_root / "hooks" / "hooks.json").read_text())
    hooks = [h for g in data["hooks"]["SessionStart"] for h in g["hooks"] if h.get("type") == "command"]
    assert len(hooks) == 1, f"expected exactly one SessionStart command hook, found {len(hooks)}"
    return hooks[0]["command"]


def run_hook(start: Path, plugin_root: Path = PLUGIN) -> subprocess.CompletedProcess:
    """Run the declared hook the way Claude Code does for a session started in `start`."""
    root = str(plugin_root)
    sid = str(uuid.uuid4())
    payload = {"session_id": sid, "transcript_path": str(Path(tempfile.gettempdir()) / f"{sid}.jsonl"),
               "cwd": str(start), "hook_event_name": "SessionStart", "source": "startup"}
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
    env.update(CLAUDE_PLUGIN_ROOT=root, CLAUDE_PROJECT_DIR=str(start))
    return subprocess.run(["bash", "-c", declared_command(plugin_root).replace("${CLAUDE_PLUGIN_ROOT}", root)],
                          input=json.dumps(payload).encode(), cwd=start, env=env, capture_output=True, timeout=60)


def supplied(proc: subprocess.CompletedProcess) -> str:
    """The flow text the hook supplied, or '' when it was silent."""
    if proc.returncode != 0 or not proc.stdout.strip():
        return ""
    try:
        out = json.loads(proc.stdout)
    except ValueError:
        return ""
    text = (out.get("hookSpecificOutput") or {}).get("additionalContext") if isinstance(out, dict) else None
    return text if isinstance(text, str) else ""


def copy_kit(dest: Path) -> Path:
    """The working tree as it stands (tracked and new files), without tests/ and eval results."""
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO,
                            capture_output=True, check=True).stdout.decode().split("\0")
    for rel in filter(None, listed):
        if rel.startswith(("tests/", "evals/results/")) or not (REPO / rel).is_file():
            continue
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dest / rel)
    (dest / "evals" / "results").mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    git(dest, "add", "-A")
    git(dest, "commit", "-qm", "copy")
    return dest

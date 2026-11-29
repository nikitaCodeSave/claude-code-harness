"""Shared helpers for the acceptance tests of issue #4 (spec #2): setup installs the new shape.

The interfaces under test are the ones the ticket names: the three templates under
`plugins/harness/skills/harness/templates/`, the setup skill's own text (`SKILL.md`, by its
numbered sections), the mechanical suite (`./evals/run.sh mech`), the session-eval criteria
(`evals/criteria.md`) and their runner (`./evals/run.sh sessions`). Where a claim is about what a
project receives, the oracle is the plugin's `SessionStart` hook, run through the command
`hooks/hooks.json` declares, exactly as Claude Code runs it: a directory goes in, the flow text
comes out or nothing does.

The marker (fixed in #3, see GLOSSARY.md): a line that is exactly `<!-- harness -->` in a
`CLAUDE.md` between the session's directory and the repository root.

`fixtures/old-kit-block.md` is the *How we work* and *Project knowledge* sections of the root
template, taken verbatim at the commit these tests were written on.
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
SETUP = PLUGIN / "skills" / "harness"
SKILL = SETUP / "SKILL.md"
ROOT_TEMPLATE = SETUP / "templates" / "CLAUDE.md"
COMPONENT_TEMPLATE = SETUP / "templates" / "component-CLAUDE.md"
SETTINGS_TEMPLATE = SETUP / "templates" / "settings.json"
CRITERIA = REPO / "evals" / "criteria.md"
MARKER = "<!-- harness -->"
OLD_BLOCK = (HERE / "fixtures" / "old-kit-block.md").read_text()
LEAN_TEMPLATE = (HERE / "fixtures" / "lean-template.md").read_text()
OLD_SECTIONS = re.compile(r"how we work|project knowledge", re.I)
# `ask` on edits to `.github/workflows/**`, in any of the anchors settings accept for a project path
WORKFLOWS_ASK = re.compile(r"^Edit\((?:\./|/)?\.github/workflows/\*\*\)$")


def flat(text: str) -> str:
    """Prose wraps across lines; match it as one line."""
    return " ".join(text.split())


def h2(text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^##(?!#)\s+(.+?)\s*$", text, re.M)]


def h2_section(text: str, heading: re.Pattern | str) -> str | None:
    """The body of the first `## ` section whose heading matches, up to the next `## ` heading."""
    pat = re.compile(heading) if isinstance(heading, str) else heading
    out, inside = [], False
    for line in text.splitlines():
        m = re.match(r"^##(?!#)\s+(.+?)\s*$", line)
        if m:
            if inside:
                break
            inside = bool(pat.search(m.group(1)))
            continue
        if inside:
            out.append(line)
    return "\n".join(out) if inside or out else None


def skill_section(key: str) -> str:
    """§1–§8 by number (`## 5. ...`), or `Do not`, of the setup skill."""
    text = SKILL.read_text()
    pat = rf"^{re.escape(key)}\." if key.isdigit() else rf"^{re.escape(key)}\b"
    body = h2_section(text, pat)
    assert body is not None, f"{SKILL.relative_to(REPO)} has no '## {key}' section (headings: {h2(text)})"
    return body


def skill_outside_s3() -> str:
    """The setup skill without §3 (the paths), which #5 rewrites."""
    text = SKILL.read_text()
    s3 = skill_section("3")
    return text.replace(s3, "") if s3 else text


def items(text: str) -> list[str]:
    """List items (`- ...` with their continuation lines), each flattened to one line."""
    out: list[list[str]] = []
    current: list[str] | None = None
    for line in text.splitlines():
        if re.match(r"^\s*[-*]\s+", line):
            current = [line]
            out.append(current)
        elif current is not None and line.strip() and line[:1].isspace():
            current.append(line)
        else:
            current = None  # a blank or unindented line ends the item
    return [flat(" ".join(i)) for i in out]


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def root_budget() -> int:
    """The line budget the §2 table of the setup skill states for the root CLAUDE.md (its largest number)."""
    rows = [r for r in table_rows(skill_section("2")) if "CLAUDE.md" in r[0] and "root" in r[0].lower()]
    assert rows, "the §2 table has no row for the root CLAUDE.md"
    numbers = [int(n) for n in re.findall(r"\d+", rows[0][-1])]
    assert numbers, f"the §2 root row states no line budget: {rows[0][-1]!r}"
    return max(numbers)


def with_marker(claude_md: str) -> str:
    """A CLAUDE.md as setup leaves it: the marker as its own line (after the title) if absent."""
    if MARKER in claude_md.splitlines():
        return claude_md
    first, _, rest = claude_md.partition("\n")
    return f"{first}\n{MARKER}\n{rest}"


def git(path: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=acceptance", "-c", "user.email=acceptance@example.invalid", *args],
        cwd=path, check=True, capture_output=True,
    )


def make_repo(path: Path, files: dict[str, str]) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q")
    for rel, text in files.items():
        (path / rel).parent.mkdir(parents=True, exist_ok=True)
        (path / rel).write_text(text)
    git(path, "add", "-A")
    git(path, "commit", "-qm", "base", "--allow-empty")
    return path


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


def mech(kit: Path) -> tuple[int, str]:
    proc = subprocess.run(["bash", "evals/run.sh", "mech"], cwd=kit, capture_output=True, text=True, timeout=600)
    return proc.returncode, proc.stdout + proc.stderr


def fails(output: str) -> str:
    return "\n".join(line for line in output.splitlines() if "FAIL" in line) or output[-2000:]

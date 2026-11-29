"""Shared helpers for the acceptance tests of issue #7 (spec #2): `/harness:wrap` in five steps;
`/harness:skill` absorbs `/harness:trajectory`, so the kit ships eight user-invoked commands.

The interfaces under test are the ones the ticket names: the text of the two commands the model
reads when they are typed (`plugins/harness/skills/wrap/SKILL.md` and
`plugins/harness/skills/skill/SKILL.md`, frontmatter included, since the description is what the
`/` menu shows), the manual (`docs/manual.md` and its `.ru.md` twin) for the helper list, the
plugin's tree for what it ships, and `./evals/run.sh mech` for M8 and the green suite.

Expected values come from #7 and from #2 ("Implementation Decisions → Commands (eight, all
user-invoked)", user stories 23–27).

The commands' layout is the builder's: a step may be a numbered list item with what is nested
under it, or a numbered heading with what follows it. `steps()` reads either.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLUGIN = REPO / "plugins" / "harness"
WRAP = PLUGIN / "skills" / "wrap" / "SKILL.md"
SKILL = PLUGIN / "skills" / "skill" / "SKILL.md"
MANUALS = [REPO / "docs" / "manual.md", REPO / "docs" / "manual.ru.md"]
# the eight commands of #2 ("Commands (eight, all user-invoked)")
EIGHT = {"start", "task", "bugfix", "tests", "build", "check", "wrap", "skill"}


def flat(text: str) -> str:
    """Prose wraps across lines; match it as one line."""
    return " ".join(text.split())


def split_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def body(path: Path) -> str:
    return split_frontmatter(path.read_text())[1]


def blocks(text: str) -> list[str]:
    """Top-level list items (with what is nested under them), paragraphs and fenced blocks, each
    flattened to one line."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    fenced = False
    blank_before = True
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            if not fenced:
                cur = [line]
                out.append(cur)
            else:
                assert cur is not None
                cur.append(line)
                cur = None
            fenced = not fenced
            blank_before = False
            continue
        if fenced:
            assert cur is not None
            cur.append(line)
            continue
        if not line.strip():
            blank_before = True
            continue
        indented = line[:1] in (" ", "\t")
        top_item = re.match(r"^(?:[-*+]|\d+[.)])\s+", line)
        if cur is None or top_item or (blank_before and not indented):
            cur = [line]
            out.append(cur)
        else:
            cur.append(line)
        blank_before = False
    return [flat(" ".join(b)) for b in out]


def steps(text: str) -> list[str]:
    """A command's steps in order, each flattened to one line: its top-level numbered list items with
    what is nested under them, or, when it has none, its numbered headings with what follows each."""
    items = [b for b in blocks(text) if re.match(r"^\d+[.)]\s", b)]
    if items:
        return items
    out: list[list[str]] = []
    cur: list[str] | None = None
    for line in text.splitlines():
        if re.match(r"^#{1,6}\s+(?:step\s+)?\d+\b", line, re.I):
            cur = [line]
            out.append(cur)
        elif re.match(r"^#{1,6}\s", line):
            cur = None
        elif cur is not None:
            cur.append(line)
    return [flat(" ".join(s)) for s in out]


def label(step: str) -> str:
    """A step's bold label, or its first words."""
    m = re.match(r"^(?:\d+[.)]|#{1,6}[^*]*?)\s*\*\*(.+?)\*\*", step)
    return m.group(1) if m else step[:60]


def missing(text: str, checks: dict) -> list[str]:
    """The names of the checks `text` fails; a check is a regex (case-insensitive) or a predicate."""
    out = []
    for name, check in checks.items():
        ok = check(text) if callable(check) else re.search(check, text, re.I)
        if not ok:
            out.append(name)
    return out


def commands(plugin: Path) -> set[str]:
    """The plugin's user-invoked commands: every `skills/<name>/SKILL.md` but the setup skill."""
    return {p.parent.name for p in (plugin / "skills").glob("*/SKILL.md")} - {"harness"}


# --- the mechanical suite on a copy of the working tree ------------------------------------------

def git(path: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.name=acceptance", "-c", "user.email=acceptance@example.invalid", *args],
        cwd=path, check=check, capture_output=True, text=True,
    )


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
    """(exit code, full output) of `./evals/run.sh mech` in `kit`."""
    proc = subprocess.run(["bash", "evals/run.sh", "mech"], cwd=kit, env=dict(os.environ),
                          capture_output=True, text=True, timeout=600)
    return proc.returncode, proc.stdout + proc.stderr


def fails(out: str) -> str:
    """The FAIL lines and what is indented under them; the tail if there are none."""
    lines = out.splitlines()
    keep = [ln for ln in lines if "FAIL" in ln or ln.startswith("    ")]
    return "\n".join(keep) if keep else "\n".join(lines[-40:])


SECTION = re.compile(r"^([MH]\d+) — ")


def section(out: str, key: str) -> str:
    """The output of one check group (`M8`, `H2`, ...): its header and the lines under it."""
    keep, inside = [], False
    for line in out.splitlines():
        m = SECTION.match(line)
        if m:
            inside = m.group(1) == key
        elif line.startswith(("== ", "mechanical:")):
            inside = False
        if inside:
            keep.append(line)
    return "\n".join(keep)


def failing_groups(out: str) -> set[str]:
    """The check groups with at least one FAIL line."""
    groups, cur = set(), None
    for line in out.splitlines():
        m = SECTION.match(line)
        if m:
            cur = m.group(1)
        elif re.match(r"^\s+FAIL\b", line) and cur:
            groups.add(cur)
    return groups


# --- planting a different number of commands ----------------------------------------------------

# the commands a plant may remove: not `start` or `wrap`, whose text M9 reads, and never the setup skill
REMOVABLE = ("trajectory", "bugfix", "tests", "build", "check", "task", "skill")
# where M8 looks for `/harness:<name>` mentions; the plant keeps each of them resolving
MENTION_SCOPE = ("README.md", "README.ru.md", "docs", "plugins")
PLANTED = """---
name: {name}
description: "A command planted by the acceptance tests."
disable-model-invocation: true
---

Planted by the acceptance tests.
"""


def _text_files(kit: Path):
    for p in kit.rglob("*"):
        if ".git" in p.relative_to(kit).parts or not p.is_file():
            continue
        try:
            yield p, p.read_text()
        except UnicodeDecodeError:
            continue


def unresolved_mentions(kit: Path) -> list[str]:
    """`/harness:<name>` mentions in M8's scope with no `skills/<name>/SKILL.md` behind them."""
    out = []
    for top in MENTION_SCOPE:
        root = kit / top
        files = [root] if root.is_file() else [p for p in root.rglob("*") if p.is_file()] if root.is_dir() else []
        for p in files:
            try:
                text = p.read_text()
            except UnicodeDecodeError:
                continue
            for name in re.findall(r"/harness:([a-z-]+)", text):
                if not (kit / "plugins" / "harness" / "skills" / name / "SKILL.md").is_file():
                    out.append(f"/harness:{name} in {p.relative_to(kit)}")
    return out


def set_command_count(kit: Path, n: int) -> set[str]:
    """Make the copy ship `n` commands and nothing else different for M8: extra ones are planted
    user-invoked and unmentioned; removed ones have every `/harness:<name>` and `skills/<name>/`
    mention pointed at `/harness:start`, so each mention still resolves. Returns the commands."""
    plugin = kit / "plugins" / "harness"
    have = commands(plugin)
    i = 0
    while len(have) < n:
        i += 1
        name = f"planted-{i}"
        d = plugin / "skills" / name
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(PLANTED.format(name=name))
        have = commands(plugin)
    gone = [c for c in REMOVABLE if c in have][: max(0, len(have) - n)]
    for c in gone:
        shutil.rmtree(plugin / "skills" / c)
    if gone:
        pat = re.compile(r"/harness:(" + "|".join(map(re.escape, gone)) + r")(?![\w-])")
        path = re.compile(r"skills/(" + "|".join(map(re.escape, gone)) + r")/")
        for p, text in _text_files(kit):
            new = path.sub("skills/start/", pat.sub("/harness:start", text))
            if new != text:
                p.write_text(new)
    have = commands(plugin)
    assert len(have) == n, f"the plant left {len(have)} commands, not {n}: {sorted(have)}"
    left = unresolved_mentions(kit)
    assert not left, f"the plant left mentions M8 cannot resolve, so a red M8 would not be the count's: {left}"
    return have

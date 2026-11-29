"""Reading the record #8 asks for.

The measured flow scenario is the lab's `pipeline-ab` bench, stand "команды кита" (N / C): the
owner types the brief and nothing else, a busy owner answers questions before work, a hidden
oracle scores acceptance. Its block arm is N — the kit's `CLAUDE.md` with *How we work* and
*Project knowledge* — and the block got full acceptance in 9 runs of 9
(`results-harness/`, `RESULTS.md`).

A run is told apart by the kit commit its `meta.json` names, read from this repository's history,
not by an arm letter the build picks:
- block kit: no `plugins/harness/hooks/hooks.json`, the root template carries the old kit block;
- hook kit: the hook is declared, the root template has the marker and no old kit block.
A hook-variant run is a run with a hook kit that is not the command arm C (the scenario has no
command typed)."""
import json
import os
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[3]
LAB = Path(os.environ.get("HARNESS_LAB", Path.home() / "PROJECTS" / "Harnesses-Claude")).expanduser()
BENCH = LAB / ".claude" / "benchmark" / "pipeline-ab"
ORIGINAL = BENCH / "results-harness"
RESULTS_MD = BENCH / "RESULTS.md"
PROJECTS = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"

ISSUE, RELEASE_ISSUE, RELEASE_VERSION = 8, 9, "4.0.0"
ORIGINAL_LINE = "100% приёмки: N 9/9, C 8/9"  # how the block's result is written in the record
BLOCK_TALLY = "9/9"

TEMPLATE = "plugins/harness/skills/harness/templates/CLAUDE.md"
HOOKS = "plugins/harness/hooks/hooks.json"
OLD_BLOCK = ("## How we work", "## Project knowledge")
MARKER = "<!-- harness -->"

needs_lab = pytest.mark.skipif(not BENCH.is_dir(), reason=f"the lab bench is not on this machine: {BENCH} (set HARNESS_LAB)")
needs_gh = pytest.mark.skipif(shutil.which("gh") is None, reason="gh CLI not on PATH")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def gh_json(*args):
    p = subprocess.run(["gh", *args], cwd=KIT, capture_output=True, text=True)
    assert p.returncode == 0, f"gh {' '.join(args)}: {p.stderr.strip()}"
    return json.loads(p.stdout)


@lru_cache(None)
def kit_file(commit, path):
    p = git(KIT, "show", f"{commit}:{path}")
    return p.stdout if p.returncode == 0 else None


def has_heading(text, heading):
    return re.search(rf"^{re.escape(heading)}\s*$", text, re.M) is not None


@lru_cache(None)
def kit_kind(commit):
    if not commit:
        return None
    template = kit_file(commit, TEMPLATE)
    if template is None:
        return "unknown"
    hook = kit_file(commit, HOOKS) is not None
    block = all(has_heading(template, h) for h in OLD_BLOCK)
    if hook and MARKER in template and not any(has_heading(template, h) for h in OLD_BLOCK):
        return "hook"
    if not hook and block:
        return "block"
    return "other"


def load(path):
    return json.loads(path.read_text()) if path.exists() else None


class Run:
    def __init__(self, d):
        self.dir, self.task, self.name = d, d.parent.name, d.name
        self.meta = load(d / "meta.json") or {}
        self.score = load(d / "score.json")
        self.calls = sorted((json.loads(p.read_text()) for p in (d / "calls").glob("*.json")),
                            key=lambda c: c.get("n", 0))

    def __repr__(self):
        return f"{self.dir.parent.parent.name}/{self.task}/{self.name}"

    @property
    def arm(self):
        return self.meta.get("arm")

    @property
    def kit(self):
        return kit_kind(self.meta.get("kit_commit"))

    def valid(self):
        """The bench's own rule: a run with a driver error, a leak or tampered tests is excluded."""
        s = self.score
        return bool(s) and bool((s.get("acceptance") or {}).get("total")) and not s.get("errors") \
            and not self.meta.get("errors") and not s.get("leaks") and not s.get("acceptance_tampered")

    def acceptance(self):
        a = (self.score or {})["acceptance"]
        return 100.0 * a["passed"] / a["total"]

    def first_prompt(self):
        dev = [c for c in self.calls if c.get("role") == "dev"]
        return dev[0].get("prompt") if dev else None

    def dev_sessions(self):
        return sorted({c["session"] for c in self.calls if c.get("role") == "dev" and c.get("session")})


def all_runs():
    if not BENCH.is_dir():
        return []
    return [Run(m.parent) for m in sorted(BENCH.glob("results*/*/*/meta.json"))]


def block_runs():
    return [r for r in all_runs() if r.dir.parent.parent == ORIGINAL and r.arm == "N" and r.kit == "block"]


def hook_runs():
    return [r for r in all_runs() if r.kit == "hook" and r.arm != "C"]


def valid_hook_runs():
    return [r for r in hook_runs() if r.valid()]


def no_hook_runs_message():
    kits = sorted({(r.meta.get("kit_commit"), r.kit) for r in all_runs()}, key=str)
    return (f"no hook-variant run under {BENCH}/results*/: no run's meta.json names a kit commit with "
            f"{HOOKS} and a root template without the old kit block. Kit commits seen: {kits}")


def tally(runs):
    """(runs at full acceptance, runs) — the form the record gives the block: 9/9."""
    return sum(1 for r in runs if r.acceptance() == 100.0), len(runs)


def states_tally(text, k, n):
    return re.search(rf"(?<!\d){k}\s*(?:/|of|из)\s*{n}(?!\d)", text) is not None


def worse_tasks(hooks, blocks):
    """Tasks where some hook run scored below every block run of that task (the block got 100 in all
    nine, so any hook run under full acceptance is worse than anything the block did)."""
    out = {}
    for task in sorted({r.task for r in hooks}):
        b = [r.acceptance() for r in blocks if r.task == task and r.valid()]
        h = [r.acceptance() for r in hooks if r.task == task]
        if b and min(h) < min(b):
            out[task] = (min(h), min(b))
    return out


def transcript(run, session):
    found = list(run.dir.rglob(f"{session}.jsonl")) + list(PROJECTS.glob(f"*/{session}.jsonl"))
    return found[0] if found else None


def flow_attachments(path):
    n = 0
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        a = e.get("attachment") or {}
        if (e.get("type") == "attachment" and a.get("type") == "hook_additional_context"
                and a.get("hookEvent") == "SessionStart" and "/harness:start" in "".join(a.get("content") or [])):
            n += 1
    return n


def sections(text):
    """(heading, body) per markdown heading; the body runs to the next heading of the same or a higher level."""
    lines = text.splitlines()
    heads = [(i, len(m.group(1)), m.group(2)) for i, l in enumerate(lines)
             if (m := re.match(r"^(#{1,6})\s+(.*)$", l))]
    out = []
    for j, (i, level, title) in enumerate(heads):
        end = next((k for k, lv, _ in heads[j + 1:] if lv <= level), len(lines))
        out.append((title, "\n".join(lines[i + 1:end])))
    return out


def issue_comments(number):
    return [c["body"] for c in gh_json("issue", "view", str(number), "--json", "comments")["comments"]]

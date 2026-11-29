"""#4, criterion 7: session-eval criteria A and B are updated before the runs, and
`./evals/run.sh sessions` passes A and B.

#2, seam 4: the session evals check what setup writes — the template without the flow, and the
marker. The criteria are read from `evals/criteria.md`; the run is `./evals/run.sh sessions` with
`KIT_SESSIONS="a1 b1"`, in a copy of the working tree so the repository's own eval results stay as
they are. What A and B then wrote is also checked here, independently of the runner's own
checks: the marker, no old kit block, the flow actually supplied by the hook (from the root, and
in B from a component directory), and the `ask` rules setup installs.

The headless part costs two setup sessions (~10 min, the subscription); deselect it with
`-m 'not headless'`."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from setupshape import (CRITERIA, MARKER, OLD_BLOCK, OLD_SECTIONS, PLUGIN, WORKFLOWS_ASK, copy_kit, flat, h2,
                        h2_section, items, root_budget, run_hook, supplied)

NEGATION = re.compile(r"\b(?:no|not|without|absent|neither|nor|none)\b", re.I)


def criteria(letter: str) -> str:
    body = h2_section(CRITERIA.read_text(), rf"^{letter}\b")
    assert body is not None, f"evals/criteria.md has no section {letter} (headings: {h2(CRITERIA.read_text())})"
    return body


def test_criteria_a_and_b_check_what_setup_now_writes():
    a, b = criteria("A"), criteria("B")
    assert MARKER in a or re.search(r"\bmarker\b", a, re.I), "criteria A do not check that setup writes the marker"
    for letter, body in (("A", a), ("B", b)):
        demanded = [i for i in items(body) if OLD_SECTIONS.search(i) and not NEGATION.search(i)]
        assert not demanded, f"criteria {letter} still demand the flow's sections: {demanded}"
        assert not re.search(r"\b120\b", body), f"criteria {letter} still hold the old 120-line budget"


# --- the runs ---------------------------------------------------------------------------------

RUNS = ("a1", "b1")


@pytest.fixture(scope="module")
def sessions(tmp_path_factory):
    """(exit code, output, {run id: workspace}) of `./evals/run.sh sessions` for A and B."""
    kit = copy_kit(tmp_path_factory.mktemp("sessions") / "kit")
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
    env["KIT_SESSIONS"] = " ".join(RUNS)
    proc = subprocess.run(["bash", "evals/run.sh", "sessions"], cwd=kit, env=env, capture_output=True,
                          text=True, timeout=3600)
    ws = {}
    for run in RUNS:
        f = kit / "evals" / "results" / f"{run}.ws"
        ws[run] = Path(f.read_text().strip()) if f.is_file() else None
    return proc.returncode, proc.stdout + proc.stderr, ws


def workspace(sessions, run) -> Path:
    path = sessions[2][run]
    assert path and (path / "CLAUDE.md").is_file(), f"run {run} left no root CLAUDE.md ({path})\n{sessions[1][-1500:]}"
    return path


@pytest.mark.parametrize("run", RUNS)
@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_setup_writes_the_marker_where_the_hook_finds_it(sessions, run):
    ws = workspace(sessions, run)
    text = (ws / "CLAUDE.md").read_text()
    assert MARKER in text.splitlines(), f"run {run}: the root CLAUDE.md has no marker line"
    starts = [ws] + ([ws / "services" / "api"] if (ws / "services" / "api").is_dir() else [])
    for start in starts:
        assert supplied(run_hook(start, PLUGIN)), f"run {run}: the hook supplied nothing from {start.relative_to(ws) or '.'}"


@pytest.mark.parametrize("run", RUNS)
@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_setup_writes_the_lean_root_file_without_the_old_kit_block(sessions, run):
    ws = workspace(sessions, run)
    text = (ws / "CLAUDE.md").read_text()
    stale = [h for h in h2(text) if OLD_SECTIONS.search(h)]
    assert not stale, f"run {run}: the root CLAUDE.md carries the flow's sections: {stale}"
    copied = [line for line in (flat(x) for x in OLD_BLOCK.splitlines()) if len(line) >= 40 and line in flat(text)]
    assert not copied, f"run {run}: the root CLAUDE.md copies lines of the old kit block: {copied[:3]}"
    budget = root_budget()
    n = len(text.splitlines())
    assert n <= budget, f"run {run}: the root CLAUDE.md is {n} lines, over the {budget} §2 states"


@pytest.mark.parametrize("run", RUNS)
@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_setup_installs_the_ask_rules(sessions, run):
    ws = workspace(sessions, run)
    ask = json.loads((ws / ".claude" / "settings.json").read_text())["permissions"].get("ask", [])
    assert any(WORKFLOWS_ASK.match(r) for r in ask), f"run {run}: no `ask` on edits to .github/workflows/**: {ask}"
    if (ws / "contracts").is_dir():  # B: the shared contract goes under ask (already so at the commit
        # these tests were written on; kept so the rewrite keeps it)
        assert any(re.search(r"contracts/|order\.schema\.json", r) for r in ask), \
            f"run {run}: the contract path is not under `ask`: {ask}"


@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_run_sh_sessions_passes_a_and_b_on_the_updated_criteria(sessions):
    code, out, _ = sessions
    checks = re.findall(r"^\s*(PASS|FAIL) ([AB]\d+) (.*)$", out, re.M)
    assert code == 0, f"./evals/run.sh sessions failed (exit {code}):\n{out[-2500:]}"
    for letter in "AB":
        mine = [c for c in checks if c[1].startswith(letter)]
        assert mine and all(c[0] == "PASS" for c in mine), f"criteria {letter}: {mine}"
    a = [c for c in checks if c[1].startswith("A")]
    assert any(re.search(r"marker", c[2], re.I) for c in a), \
        f"no A check of the run is about the marker, so the runner still checks the old shape: {a}"

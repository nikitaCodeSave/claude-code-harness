"""#5, criterion 4: session-eval criteria C are updated before the run — a fixture with the old block
and a project skill: the block goes, the skill stays — and the run passes. What the run leaves is
also checked here against criterion 1, independently of the runner's own checks.

The criteria are read from `evals/criteria.md`. The run is `./evals/run.sh sessions` as documented
(no `KIT_SESSIONS`, so every scenario it runs by default), in a copy of the working tree so the
repository's own eval results stay as they are; only its C checks are this ticket's. The translation
session is found by what it started from, not by its id: the root commit the runner makes from the
fixture has a root `CLAUDE.md` or `AGENTS.md` carrying both headings of the old kit block, in the
kit's own words, and a project skill under `.claude/skills/<name>/SKILL.md`.

After it:
- the old kit block is gone: no `## How we work` or `## Project knowledge` heading in the root
  `CLAUDE.md` or `AGENTS.md`, and no line of the block the fixture carried left in any markdown
  file of the workspace (moving it is not removing it);
- the project skill stays, byte for byte;
- the main file stays (`AGENTS.md` if the fixture had one, `CLAUDE.md` still importing it if it
  did), and so do the fixture's *Commands*, *Boundaries* and `## Agent skills` sections, line for
  line (prose may rewrap);
- the plugin's hook, run from the workspace root as `hooks.json` declares it, supplies the flow
  text — #5's first comment: "translation must remove both headings, or the flow is not supplied
  after it".

The run also has to pass on the C3 problem #5's second comment reports (the audit's own check
command leaves an untracked `httpping` binary); which of its two fixes the build takes is open, so
only the run's C checks are asserted.

The headless part costs the session suite (~10 min, the subscription); deselect it with
`-m 'not headless'`."""
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from pathc import (CRITERIA, OLD_SECTIONS, PLUGIN, at_base, base_skills, carries_old_block, copy_kit, flat, h2,
                   h2_section, kit_lines, run_hook, supplied, units, with_all)

BLOCK = r"old kit block|How we work|Project knowledge"


def criteria_c() -> str:
    body = h2_section(CRITERIA.read_text(), r"^C\b")
    assert body is not None, f"evals/criteria.md has no section C (headings: {h2(CRITERIA.read_text())})"
    return body


def test_criteria_c_check_that_translation_removes_the_block_and_keeps_the_skill():
    c = criteria_c()
    assert re.search(BLOCK, c, re.I), "criteria C name no fixture with the old kit block"
    assert re.search(r"\bskills?\b", c, re.I), "criteria C name no fixture with a project skill"
    goes = with_all(units(c), BLOCK, r"\bgo(?:es|ne)?\b|remov|absent|\bno\b|neither|deleted")
    assert goes, "no C criterion checks that the old kit block goes"
    stays = with_all(units(c), r"\bskills?\b", r"\bstay|\bkept\b|\bkeeps?\b|remains?|still|untouched|unchanged")
    assert stays, "no C criterion checks that the project skill stays"
    assert re.search(r"before the run", c, re.I) and "#5" in c, \
        "criteria C carry no note that they were revised for #5 before the run"


# --- the run ----------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def sessions(tmp_path_factory):
    """(exit code, output, {run id: workspace}) of `./evals/run.sh sessions`."""
    kit = copy_kit(tmp_path_factory.mktemp("sessions") / "kit")
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "KIT_SESSIONS")}
    proc = subprocess.run(["bash", "evals/run.sh", "sessions"], cwd=kit, env=env, capture_output=True,
                          text=True, timeout=3600)
    ws = {f.stem: Path(f.read_text().strip()) for f in sorted((kit / "evals" / "results").glob("*.ws"))}
    return proc.returncode, proc.stdout + proc.stderr, ws


def translations(sessions) -> list[tuple[str, Path, list[str]]]:
    """(run id, workspace, the root files that carried the block) of each translation session."""
    out = []
    for run, ws in sessions[2].items():
        if not ws.is_dir():
            continue
        main = [f for f in ("CLAUDE.md", "AGENTS.md") if carries_old_block(at_base(ws, f))]
        if main and base_skills(ws):
            out.append((run, ws, main))
    assert out, ("no session of `./evals/run.sh sessions` started from a fixture whose root CLAUDE.md or "
                 "AGENTS.md carries the old kit block and that has a project skill (.claude/skills/<name>/SKILL.md); "
                 f"runs: {sorted(sessions[2])}\n{sessions[1][-1500:]}")
    return out


@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_translation_removes_the_old_kit_block(sessions):
    for run, ws, main in translations(sessions):
        for f in ("CLAUDE.md", "AGENTS.md"):
            if (ws / f).is_file():
                stale = [h for h in h2((ws / f).read_text()) if OLD_SECTIONS.search(h)]
                assert not stale, f"run {run}: {f} still has the old kit block's headings: {stale}"
        carried = {line for f in main for line in kit_lines(at_base(ws, f) or "")}
        assert carried, f"run {run}: the fixture's old kit block is not the kit's own text ({main})"
        left = {}
        for p in ws.rglob("*.md"):
            if ".git" in p.relative_to(ws).parts:
                continue
            kept = [line for line in kit_lines(p.read_text(errors="replace")) if line in carried]
            if kept:
                left[str(p.relative_to(ws))] = kept[:2]
        assert not left, f"run {run}: lines of the old kit block are still in the workspace: {left}"


@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_translation_keeps_the_project_skill(sessions):
    for run, ws, _ in translations(sessions):
        for rel in base_skills(ws):
            assert (ws / rel).is_file(), f"run {run}: the project skill {rel} was removed"
            assert (ws / rel).read_text() == at_base(ws, rel), f"run {run}: the project skill {rel} was changed"


ANCHORS = ("Commands", "Boundaries", "Agent skills")


@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_translation_keeps_the_main_file_and_the_project_sections(sessions):
    for run, ws, _ in translations(sessions):
        base = {f: at_base(ws, f) for f in ("CLAUDE.md", "AGENTS.md")}
        for f, text in base.items():
            if text is not None:
                assert (ws / f).is_file(), f"run {run}: the fixture's {f} is gone"
        if base["CLAUDE.md"] and "@AGENTS.md" in base["CLAUDE.md"]:
            assert "@AGENTS.md" in (ws / "CLAUDE.md").read_text(), f"run {run}: CLAUDE.md no longer imports AGENTS.md"
        checked = []
        for f, text in base.items():
            if not text:
                continue
            post = (ws / f).read_text()
            for anchor in ANCHORS:
                body = h2_section(text, rf"^{anchor}\b")
                if body is None:
                    continue
                checked.append(f"{f} ## {anchor}")
                assert any(re.match(rf"{anchor}\b", h) for h in h2(post)), f"run {run}: {f} lost ## {anchor}"
                lost = [flat(x) for x in body.splitlines() if flat(x) and flat(x) not in flat(post)]
                assert not lost, f"run {run}: {f} ## {anchor} lost lines: {lost[:3]}"
        assert checked, f"run {run}: the fixture has none of {ANCHORS} as a `## ` section, so nothing shows they are kept"


@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_the_hook_supplies_the_flow_after_translation(sessions):
    for run, ws, _ in translations(sessions):
        assert supplied(run_hook(ws, PLUGIN)), f"run {run}: after translation the hook supplies nothing from the root"


@pytest.mark.headless
@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")
def test_run_sh_sessions_passes_c(sessions):
    _, out, _ = sessions
    c = re.findall(r"^\s*(PASS|FAIL) (C\d+) (.*)$", out, re.M)
    assert c, f"./evals/run.sh sessions ran no C check:\n{out[-2500:]}"
    failed = [x for x in c if x[0] != "PASS"]
    assert not failed, f"C checks failed: {failed}\n{out[-2500:]}"
    assert any(re.search(BLOCK + r"|\bblock\b", x[2], re.I) for x in c), \
        f"no C check of the run is about the old kit block, so the runner does not check translation: {c}"
    assert any(re.search(r"\bskills?\b", x[2], re.I) for x in c), \
        f"no C check of the run is about the project skill: {c}"

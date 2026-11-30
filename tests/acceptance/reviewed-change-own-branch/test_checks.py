"""#16, *Checks*.

- `./evals/run.sh mech` exits 0. The phrases `evals/mech/kit_consistency.sh` pins in `/harness:wrap`
  stay, or the check changes with them and is shown failing on a planted defect next to a green
  control.
- `./evals/run.sh hook` passes.

The phrases are read from the suite's own output (`PASS /harness:wrap: '<phrase>'`), so the test
follows the check wherever the builder takes it. On a copy of the tree, the control — the copy as it
stands — must leave the suite green; then each phrase is broken in the copy's `/harness:wrap`, one at
a time, and the suite must go red on that phrase's line. Breaking a phrase replaces every occurrence
of it, its words matched across line wraps as the suite flattens them.

Both are already true at the commit these tests were written on: they hold the build to the suite,
and to a check that still fails when a phrase it pins goes. The hook's run uses the subscription
(about a minute) and is marked `headless`."""
import re
import shutil
import subprocess

import pytest

from ownbranch import REPO, WRAP, WRAP_SCRIPT_PHRASE


def mech(kit):
    proc = subprocess.run(["bash", "evals/run.sh", "mech"], cwd=kit, capture_output=True, text=True, timeout=600)
    return proc.returncode, proc.stdout + proc.stderr


def wrap_lines(out: str) -> dict[str, str]:
    """phrase → PASS/FAIL, for each line of the suite that pins a phrase in `/harness:wrap`."""
    return {m.group(2): m.group(1) for m in map(WRAP_SCRIPT_PHRASE.match, out.splitlines()) if m}


@pytest.fixture(scope="module")
def pristine(tmp_path_factory):
    """The working tree as it stands (tracked and new files), without the tests and eval results."""
    dest = tmp_path_factory.mktemp("kit") / "kit"
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO,
                            capture_output=True, check=True).stdout.decode().split("\0")
    for rel in filter(None, listed):
        if rel.startswith(("tests/", "evals/results/")) or not (REPO / rel).is_file():
            continue
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dest / rel)
    return dest


def test_mech_exits_0():
    code, out = mech(REPO)
    assert code == 0, f"./evals/run.sh mech exited {code}:\n{out[-3000:]}"


def test_each_phrase_the_suite_pins_in_wrap_fails_it_when_planted(pristine, tmp_path):
    code, out = mech(pristine)
    assert code == 0, f"control: the suite is red on the unchanged copy:\n{out[-3000:]}"
    pinned = wrap_lines(out)
    assert pinned, "the suite pins no phrase in /harness:wrap"
    assert set(pinned.values()) == {"PASS"}, f"control: {pinned}"

    wrap = WRAP.relative_to(REPO)
    blind = {}
    for phrase in pinned:
        kit = tmp_path / f"planted-{len(blind)}-{abs(hash(phrase))}"
        shutil.copytree(pristine, kit)
        f = kit / wrap
        rx = re.compile(r"\s+".join(map(re.escape, phrase.split())))
        planted, n = rx.subn("PLANTED-DEFECT", f.read_text())
        assert n, f"the phrase is not in {wrap}, though the control passed it: {phrase!r}"
        f.write_text(planted)
        code, out = mech(kit)
        if code == 0 or wrap_lines(out).get(phrase) != "FAIL":
            blind[phrase] = f"exit {code}, line {wrap_lines(out).get(phrase)}"
        shutil.rmtree(kit)
    assert not blind, f"the suite does not fail when a phrase it pins in {wrap} goes: {blind}"


@pytest.mark.headless
def test_hook_passes():
    proc = subprocess.run(["./evals/run.sh", "hook"], cwd=REPO, capture_output=True, text=True, timeout=900)
    assert proc.returncode == 0, f"./evals/run.sh hook exited {proc.returncode}:\n{(proc.stdout + proc.stderr)[-3000:]}"

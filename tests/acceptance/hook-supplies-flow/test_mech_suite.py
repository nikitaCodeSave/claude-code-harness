"""#3, criteria 5 and 8: the mechanical suite checks the hook (marker present / absent, start from
a subdirectory, old block present, exactly one output field, under the ceiling, byte-identical
across two runs, no first-person "I"), each check shown to fail on a planted defect, and
`./evals/run.sh mech` exits 0.

How the defect is planted: a copy of the working tree gets its `hooks/hooks.json` command
replaced by `planted_hook.py <mode> <original command>`, which runs the real hook and breaks one
property of its output. The control (`identity`) passes the output through and must leave the
suite green, so a red run is the planted defect's doing. This relies on one contract: the
mechanical suite runs the hook through the command `hooks/hooks.json` declares — the same seam
Claude Code uses."""
import json
import shlex
import shutil
import subprocess
import sys

import pytest

from hookflow import HERE, REPO, git, hooks_file

WRAPPER = HERE / "planted_hook.py"


@pytest.fixture(scope="module")
def pristine(tmp_path_factory):
    """The working tree as it stands (tracked and new files), without this test directory."""
    dest = tmp_path_factory.mktemp("kit") / "kit"
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO,
                            capture_output=True, check=True).stdout.decode().split("\0")
    for rel in filter(None, listed):
        if rel.startswith(("tests/", "evals/results/")) or not (REPO / rel).is_file():
            continue
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dest / rel)
    git(dest, "init", "-q")
    git(dest, "add", "-A")
    git(dest, "commit", "-qm", "copy")
    return dest


def planted(pristine, tmp_path, mode):
    kit = tmp_path / "kit"
    shutil.copytree(pristine, kit, symlinks=True)
    plugin = kit / "plugins" / "harness"
    f = hooks_file(plugin)
    assert f.is_file(), f"{hooks_file()} does not exist: no SessionStart hook to plant a defect in"
    data = json.loads(f.read_text())
    hooks = [h for g in data["hooks"]["SessionStart"] for h in g["hooks"] if h.get("type") == "command"]
    assert len(hooks) == 1, f"expected exactly one SessionStart command hook, found {len(hooks)}"
    hooks[0]["command"] = " ".join(shlex.quote(p) for p in
                                   (sys.executable, str(WRAPPER), mode, hooks[0]["command"], str(plugin)))
    f.write_text(json.dumps(data, indent=2) + "\n")
    return kit


def mech(kit):
    proc = subprocess.run(["bash", "evals/run.sh", "mech"], cwd=kit, capture_output=True, text=True, timeout=600)
    return proc.returncode, (proc.stdout + proc.stderr)[-3000:]


@pytest.fixture(scope="module")
def control(pristine, tmp_path_factory):
    """(exit code, output) of the suite with the identity wrapper; (None, why) if it can't be planted.
    Kept out of the fixture's own failure so each test fails on its assertion, not as an error."""
    try:
        return mech(planted(pristine, tmp_path_factory.mktemp("control"), "identity"))
    except AssertionError as e:
        return None, str(e)


def test_mech_is_green_with_the_hook_in_place(control):
    code, out = control
    assert code == 0, f"./evals/run.sh mech must exit 0 with the hook declared:\n{out}"


@pytest.mark.parametrize("mode", [
    "marker-present", "marker-absent", "subdirectory", "old-block",
    "two-fields", "over-ceiling", "not-static", "first-person",
])
def test_mech_fails_on_a_planted_defect(pristine, control, tmp_path, mode):
    assert control[0] == 0, f"the control run is red, so a red defect run would prove nothing:\n{control[1]}"
    code, out = mech(planted(pristine, tmp_path, mode))
    assert code != 0, f"./evals/run.sh mech stayed green with the planted defect '{mode}':\n{out}"

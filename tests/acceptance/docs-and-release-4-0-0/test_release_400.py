"""#9, criterion 7: `./scripts/release.sh 4.0.0` completes, `./evals/run.sh mech` exits 0,
`claude plugin validate .` passes.

`release.sh` writes the version into `plugin.json` and stages the release; it does not commit, and
once `v4.0.0` is tagged it refuses to run again. So "it completes" is read as what it leaves: the
version in `plugin.json` is 4.0.0 and no marketplace entry carries a version — and, so the reading
stays true after the tag, the script is also run on a fresh copy of the tree as it would be
committed, where it must complete. That run, `mech` and `validate` already pass at this commit;
they are checked here after the version so the release is held to them, not because they fail now."""
import json
import shutil
import subprocess

import pytest

from docs400 import MARKET, PLUGIN_JSON, REPO, VERSION


def tree_copy(dst):
    files = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, text=True, check=True).stdout.split("\0")
    for f in filter(None, files):
        src = REPO / f
        if src.is_file() and not src.is_symlink():
            (dst / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst / f)
    git = ["git", "-C", str(dst), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", str(dst)], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-qm", "base"], check=True)
    return dst


@pytest.mark.skipif(shutil.which("claude") is None or shutil.which("jq") is None, reason="claude or jq not on PATH")
def test_release_4_0_0_ran_and_the_kit_passes_its_checks(tmp_path):
    version = json.loads(PLUGIN_JSON.read_text())["version"]
    assert version == VERSION, \
        f"plugins/harness/.claude-plugin/plugin.json carries {version}: ./scripts/release.sh {VERSION} has not run"
    stray = [p["name"] for p in json.loads(MARKET.read_text())["plugins"] if "version" in p]
    assert not stray, f"marketplace entries carry a version: {stray}"

    kit = tree_copy(tmp_path / "kit")
    rel = subprocess.run(["./scripts/release.sh", VERSION], cwd=kit, capture_output=True, text=True)
    assert rel.returncode == 0, f"./scripts/release.sh {VERSION} did not complete:\n{rel.stdout}{rel.stderr}"

    mech = subprocess.run(["./evals/run.sh", "mech"], cwd=REPO, capture_output=True, text=True)
    assert mech.returncode == 0, f"./evals/run.sh mech exited {mech.returncode}:\n{mech.stdout[-3000:]}{mech.stderr}"

    val = subprocess.run(["claude", "plugin", "validate", "."], cwd=REPO, capture_output=True, text=True)
    assert val.returncode == 0 and "Validation passed" in val.stdout + val.stderr, \
        f"claude plugin validate . did not pass:\n{val.stdout}{val.stderr}"

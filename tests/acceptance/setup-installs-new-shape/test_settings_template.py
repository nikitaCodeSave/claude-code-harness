"""#4, criterion 3: the `settings.json` template has `ask` on `.github/workflows/**`; M6 still
passes (#2, user story 13: edits to `.github/workflows/**` ask)."""
import json
import re
import subprocess

from setupshape import REPO, SETTINGS_TEMPLATE, WORKFLOWS_ASK


def m6_block() -> str:
    out = subprocess.run(["bash", "evals/mech/kit_consistency.sh"], cwd=REPO, capture_output=True,
                         text=True, timeout=300).stdout
    m = re.search(r"^M6\b.*?(?=^M\d+\b|\Z)", out, re.M | re.S)
    assert m, f"the mechanical suite prints no M6 section:\n{out[-1500:]}"
    return m.group(0)


def test_ask_on_github_workflows_and_m6_still_passes():
    ask = json.loads(SETTINGS_TEMPLATE.read_text())["permissions"].get("ask", [])
    assert any(WORKFLOWS_ASK.match(r) for r in ask), f"no `ask` on edits to .github/workflows/**: {ask}"
    block = m6_block()
    assert "PASS" in block and "FAIL" not in block, f"M6 no longer passes:\n{block}"

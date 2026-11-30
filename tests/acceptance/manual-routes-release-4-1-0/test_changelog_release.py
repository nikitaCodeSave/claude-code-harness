"""#12, *CHANGELOG and release*, and what CHANGELOG 4.1.0 records from #11, #13 (ADR 0004), #15 and
#16 (ADR 0005).

- CHANGELOG 4.1.0 records what changed and why.
- CHANGELOG 4.1.0 carries one line: a spec left under `specs/` by 4.0 is finished or moved to the
  tracker before updating.
- Tests that pin plugin version 4.0.0 are deleted.
- `./scripts/release.sh 4.1.0` completes without a marketplace-drift error.
- `./evals/run.sh mech` exits 0.
- `claude plugin validate .` prints `✔ Validation passed`.
- 4.1.0 takes in the `## [Unreleased]` entry #16 adds (#16 and #14), records #13 with its why (one
  review in every project, `/harness:wrap` as the writer of `CODING_STANDARDS.md`), the items #12 lists
  from #11, and the `## [Unreleased]` section #15 added.

CHANGELOG 4.1.0 is the `## [4.1.0]` heading up to the next version heading. An item is recorded when
the 4.1.0 blocks that name its command (or its issue) hold everything the item names.

*A test that pins plugin version 4.0.0* is one that passes with `plugin.json` at 4.0.0 and fails when
nothing but that version changes, to 4.1.0: every other acceptance suite is run twice on a copy of the
tree, once per version, and compared. A test pinned to whichever release CHANGELOG names last is not
pinned to 4.0.0 once 4.1.0 is that release.

`release.sh` writes the version and stages the release; it does not commit, and once `v4.1.0` is
tagged it refuses to run again. So "it completes" is read as what it leaves — `plugin.json` at 4.1.0
and no marketplace entry carrying a version — and the script is also run on a fresh copy of the tree
as it would be committed, where it must complete without a marketplace-drift error. `mech` and
`validate` already pass at this commit; they are checked after the version so the release is held to
them, as #9's release test did for 4.0.0."""
import json
import re
import shutil
import subprocess

import pytest

from manual41 import CHANGELOG, HERE, MARKET, PLUGIN_JSON, REPO, VERSION, blocks, cmd, flat, missing, short


def entry() -> str:
    text = CHANGELOG.read_text()
    m = re.search(rf"(?m)^##\s+\[?{re.escape(VERSION)}\]?(?![\d.]).*$", text)
    assert m, f"CHANGELOG.md has no {VERSION} entry"
    nxt = re.search(r"(?m)^##\s+\[?\d+\.\d+\.\d+", text[m.end():])
    return text[m.start(): m.end() + (nxt.start() if nxt else len(text))]


def about(*names: str) -> str:
    """The 4.1.0 blocks that name any of `names` (a command or an issue), joined."""
    rx = "|".join(cmd(n) if n.startswith("/") else rf"{re.escape(n)}(?!\d)" for n in names)
    return " ".join(b for b in blocks(entry()) if re.search(rx, b))


WHY = r"\bwhy\b|\bbecause\b"


def test_changelog_4_1_0_records_what_changed_and_why():
    e = entry()
    gaps = missing(flat(e), {
        "the manual": r"\bmanual\b",
        "by routes": r"\broutes?\b",
        "the bases in the README": r"\bREADME\b[^.;]*?(?:How we work|\bbases?\b)|\bbases?\b[^.;]*?\bREADME\b",
        "why": WHY,
    })
    assert not gaps, f"CHANGELOG {VERSION} lacks: {gaps}"


def test_one_line_on_a_spec_left_under_specs():
    lines = [b for b in blocks(entry()) if re.search(r"(?<![\w.-])specs/", b)]
    assert len(lines) == 1, f"CHANGELOG {VERSION} has {len(lines)} lines on `specs/`, not one: {lines}"
    gaps = missing(lines[0], {
        "a spec left there by 4.0": r"\b4\.0\b|\b4\.0\.0\b",
        "finished": r"\bfinish",
        "or moved to the tracker": r"\bmov\w*\b[^.;]*?\btracker\b",
        "before updating": r"\bbefore (?:updating|you update|the update|an update)\b",
    })
    assert not gaps, f"CHANGELOG {VERSION}'s line on `specs/` lacks: {gaps}\n  {lines[0]}"


def test_4_1_0_takes_in_the_unreleased_entry():
    text = CHANGELOG.read_text()
    m = re.search(r"(?ms)^##\s+\[Unreleased\][^\n]*\n(.*?)(?=^##\s)", text)
    left = blocks(m.group(1)) if m else []
    assert not left, f"CHANGELOG.md still holds entries under [Unreleased]: {[short(b, 100) for b in left]}"
    absent = [n for n in ("#16", "#14") if not re.search(rf"{n}(?!\d)", entry())]
    assert not absent, f"CHANGELOG {VERSION} does not record {absent}"


def test_4_1_0_records_13_with_its_why():
    t = about("#13")
    gaps = missing(t, {
        "#13": r"#13",
        "one review": r"\bone review\b|/mattpocock-skills:code-review",
        "in every project": r"\bevery project\b|\ball projects\b",
        "`/harness:wrap` writes `CODING_STANDARDS.md`": lambda x: bool(re.search(cmd("/harness:wrap"), x)) and "CODING_STANDARDS" in x,
        "why": WHY,
    })
    assert not gaps, f"CHANGELOG {VERSION} does not record #13 with its why; it lacks: {gaps}\n  {short(t, 500)}"


NOT_RE_MEASURED = r"\bnot re-?measured\b|\bnot measured again\b"
FROM_11 = {
    "#11": (("#11",), {"#11": r"#11"}),
    "/harness:task writes its spec to the tracker; its prompt changed only there, not re-measured": (
        ("/harness:task",), {"tracker": r"\btracker\b", "prompt": r"\bprompt\b", "only": r"\bonly\b",
                             "not re-measured": NOT_RE_MEASURED}),
    "/harness:start: the tracker only, GitHub issues recommended, /grill-with-docs under Next, "
    "/harness:tests only with acceptance criteria": (
        ("/harness:start",), {"tracker": r"\btracker\b", "GitHub issues": r"GitHub issues",
                              "/grill-with-docs": cmd("/grill-with-docs"), "Next": r"\bNext\b",
                              "acceptance criteria": r"\bacceptance criteria\b"}),
    "/harness:tests writes no tests without criteria and names /to-tickets for a spec": (
        ("/harness:tests",), {"no tests without criteria": r"\bno tests\b|\bnever invents?\b|\bstops?\b",
                              "criteria": r"\bcriteria\b", "/to-tickets": cmd("/to-tickets")}),
    "/harness:wrap closes a finished spec in the tracker, removes no spec file": (
        ("/harness:wrap",), {"closes a spec": r"\bclos\w*\b[^.;]*?\bspecs?\b", "in the tracker": r"\btracker\b",
                             "no spec file removed": r"\bno spec file\b|\bnot (?:removed|deleted)\b|\bremoves no\b"}),
    "GitHub issues recommended, GitLab issues, `.scratch/` with no remote": (
        ("#11", "/harness:start", "/harness:task"), {"GitHub issues": r"GitHub issues", "recommended": r"\brecommend",
                                                    "GitLab": r"\bGitLab\b", "`.scratch/`": r"\.scratch/"}),
    "/harness:check gives the reviewer the spec's place in the tracker": (
        ("/harness:check",), {"the tracker": r"\btracker\b", "the reviewer": r"\breviewer\b"}),
}


@pytest.mark.parametrize("item", list(FROM_11))
def test_4_1_0_records_what_12_lists_from_11(item):
    names, checks = FROM_11[item]
    t = about(*names)
    gaps = missing(t, checks)
    assert not gaps, f"CHANGELOG {VERSION} does not record from #11 «{item}»; it lacks: {gaps}"


def test_4_1_0_records_15():
    t = about("#15", "/harness:skill")
    gaps = missing(t, {
        "#15": r"#15",
        "the primary sources": r"\bprimary sources?\b",
        "checked or marked unchecked": r"\bunchecked\b",
        "a contradiction reported": r"\bcontradict",
        "not measured": r"\bnot measured\b|\bunmeasured\b",
    })
    assert not gaps, f"CHANGELOG {VERSION} does not take in #15's entry; it lacks: {gaps}"


# --- tests that pin plugin version 4.0.0 ------------------------------------------------------

def tree_copy(dst):
    files = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, text=True, check=True).stdout.split("\0")
    for f in filter(None, files):
        src = REPO / f
        if f.startswith("evals/results/") or not src.is_file() or src.is_symlink():
            continue
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst / f)
    git = ["git", "-C", str(dst), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", str(dst)], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-qm", "base"], check=True)
    return dst


def outcomes(kit, version) -> dict[str, str]:
    pj = kit / PLUGIN_JSON.relative_to(REPO)
    data = json.loads(pj.read_text())
    data["version"] = version
    pj.write_text(json.dumps(data, indent=2) + "\n")
    out = {}
    for d in sorted((kit / "tests" / "acceptance").iterdir()):
        if not d.is_dir() or d.name == HERE.name or not any(d.glob("test_*.py")):
            continue
        proc = subprocess.run(["python3", "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "-m", "not headless"],
                              cwd=d, capture_output=True, text=True, timeout=900)
        for m in re.finditer(r"(?m)^(PASSED|FAILED|ERROR) (\S+)", proc.stdout):
            out[f"{d.name}/{m.group(2)}"] = m.group(1)
    return out


def test_no_acceptance_test_pins_plugin_version_4_0_0(tmp_path):
    kit = tree_copy(tmp_path / "kit")
    at_400 = outcomes(kit, "4.0.0")
    at_410 = outcomes(kit, VERSION)
    assert at_400, "no other acceptance test ran"
    pinned = sorted(t for t, r in at_400.items() if r == "PASSED" and at_410.get(t) != "PASSED")
    assert not pinned, (f"{len(pinned)} acceptance test(s) pass with plugin.json at 4.0.0 and fail at {VERSION}:\n  "
                        + "\n  ".join(pinned))


# --- the release ------------------------------------------------------------------------------

def test_release_4_1_0_ran_and_the_kit_passes_its_checks(tmp_path):
    version = json.loads(PLUGIN_JSON.read_text())["version"]
    assert version == VERSION, \
        f"plugins/harness/.claude-plugin/plugin.json carries {version}: ./scripts/release.sh {VERSION} has not run"
    stray = [p["name"] for p in json.loads(MARKET.read_text())["plugins"] if "version" in p]
    assert not stray, f"marketplace entries carry a version: {stray}"

    assert shutil.which("jq") and shutil.which("claude"), "jq and claude must be on PATH to run the release checks"
    kit = tree_copy(tmp_path / "kit")
    rel = subprocess.run(["./scripts/release.sh", VERSION], cwd=kit, capture_output=True, text=True)
    out = rel.stdout + rel.stderr
    assert rel.returncode == 0 and "MARKETPLACE DRIFT" not in out, \
        f"./scripts/release.sh {VERSION} did not complete without a marketplace-drift error:\n{out}"

    mech = subprocess.run(["./evals/run.sh", "mech"], cwd=REPO, capture_output=True, text=True)
    assert mech.returncode == 0, f"./evals/run.sh mech exited {mech.returncode}:\n{mech.stdout[-3000:]}{mech.stderr}"

    val = subprocess.run(["claude", "plugin", "validate", "."], cwd=REPO, capture_output=True, text=True)
    assert val.returncode == 0 and "✔ Validation passed" in val.stdout + val.stderr, \
        f"claude plugin validate . did not print ✔ Validation passed:\n{val.stdout}{val.stderr}"

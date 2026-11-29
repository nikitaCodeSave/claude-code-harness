"""#3, criterion 3: the flow text follows #2 — first line names the source, no first-person "I",
no "Stuck twice", ends with the `/harness:start` line, stays under the ceiling. Plus the output
properties #2 fixes and the mechanical seam names: exactly one output field
(`hookSpecificOutput.additionalContext`), and static output, byte-identical across runs."""
import json
import re
import time

import pytest

from hookflow import FIRST_PERSON, LIMIT, claude_md, git, lines, make_repo, run_hook, supplied_text


@pytest.fixture
def repo(tmp_path):
    return make_repo(tmp_path / "repo", claude_md(marker=True))


def flow(repo):
    return supplied_text(run_hook(repo))


def test_exactly_one_output_field(repo):
    proc = run_hook(repo)
    supplied_text(proc)
    out = json.loads(proc.stdout)
    assert list(out) == ["hookSpecificOutput"], f"top-level fields must be only hookSpecificOutput: {list(out)}"
    assert sorted(out["hookSpecificOutput"]) == ["additionalContext", "hookEventName"], out["hookSpecificOutput"].keys()
    assert out["hookSpecificOutput"]["hookEventName"] == "SessionStart"


def test_first_line_names_the_source(repo):
    text = flow(repo)
    first = lines(text)[0]
    assert re.search(r"\bharness\b", first, re.I) and re.search(r"\bplugin\b", first, re.I), \
        f"the first line must say the text comes from the harness plugin: {first!r}"


def test_no_first_person(repo):
    text = flow(repo)
    hits = sorted({m.group(0) for m in FIRST_PERSON.finditer(text)})
    assert not hits, f"the text must speak of the project owner, not in the first person: {hits}"


def test_no_stuck_twice(repo):
    text = flow(repo)
    assert not re.search(r"stuck twice", text, re.I)


def test_ends_with_the_start_line(repo):
    text = flow(repo)
    assert "/harness:start" in lines(text)[-1], f"last line: {lines(text)[-1]!r}"


def test_under_the_limit(repo):
    text = flow(repo)
    assert len(text) < LIMIT, f"{len(text)} characters"


def test_english(repo):
    text = flow(repo)
    assert not re.search(r"[\u0400-\u04FF]", text), "shipped text is English"


def test_byte_identical_across_runs(repo):
    first = run_hook(repo)
    supplied_text(first)
    (repo / "NOTES.md").write_text("later\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "later")
    time.sleep(1.1)
    second = run_hook(repo)
    assert second.stdout == first.stdout, "output changed with time, session or git state"


def test_same_text_after_clear_and_compact(repo):
    startup = run_hook(repo, source="startup")
    supplied_text(startup)
    for source in ("clear", "compact"):
        assert run_hook(repo, source=source).stdout == startup.stdout, f"source={source} changed the output"

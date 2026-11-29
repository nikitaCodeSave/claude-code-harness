"""#8, criterion 1, second half: the result is recorded with the original measurement and
summarised in a comment on #8.

The original measurement is the bench's `RESULTS.md` (the lab records a measurement in its rig's
`RESULTS.md`) and the run directories beside `results-harness/`, all committed in the lab. The
numbers the record and the comment must state are computed here from the runs' `score.json`, not
taken from either text: k/n, runs at full acceptance out of valid hook runs, against the block's 9/9."""
import re

import pytest

from gatehook import BLOCK_TALLY, ISSUE, LAB, ORIGINAL_LINE, RESULTS_MD, git, issue_comments, needs_gh, needs_lab, \
    no_hook_runs_message, sections, states_tally, tally, valid_hook_runs

pytestmark = needs_lab


def test_result_is_recorded_beside_the_block_measurement():
    runs = valid_hook_runs()
    assert runs, no_hook_runs_message()
    k, n = tally(runs)
    text = RESULTS_MD.read_text()
    assert ORIGINAL_LINE in text, f"the block's result is no longer in {RESULTS_MD}: {ORIGINAL_LINE!r}"
    hook_sections = [(h, b) for h, b in sections(text) if re.search(r"хук|hook", h, re.I)]
    assert hook_sections, f"{RESULTS_MD} has no section whose heading names the hook variant"
    assert any(states_tally(b, k, n) and BLOCK_TALLY in b for _, b in hook_sections), (
        f"no hook section of {RESULTS_MD} states the hook variant's {k}/{n} at full acceptance "
        f"next to the block's {BLOCK_TALLY}; sections: {[h for h, _ in hook_sections]}")
    paths = [str(RESULTS_MD.relative_to(LAB))] + [str(r.dir.relative_to(LAB)) for r in runs]
    untracked = [p for p in paths if not git(LAB, "ls-files", "--", p).stdout.strip()]
    assert not untracked, f"not committed in the lab: {untracked}"
    dirty = git(LAB, "status", "--porcelain", "--", *paths).stdout.strip()
    assert not dirty, f"uncommitted changes in the lab record:\n{dirty}"


@needs_gh
def test_summary_is_a_comment_on_issue_8():
    runs = valid_hook_runs()
    assert runs, no_hook_runs_message()
    k, n = tally(runs)
    comments = issue_comments(ISSUE)
    assert any(states_tally(c, k, n) and BLOCK_TALLY in c for c in comments), (
        f"no comment on #{ISSUE} states the hook variant's {k}/{n} at full acceptance against the "
        f"block's {BLOCK_TALLY}; {len(comments)} comment(s) on the issue")

"""#16, *Flow text*.

- It states one criterion: a substantive change, one that gets a review, is built on its own branch,
  committed before its review, and arrives as a pull request; a trivial change is committed to the
  main branch without a review. No other criterion for a pull request remains.
- Its review line keeps `/mattpocock-skills:code-review` against the merge-base with the main branch
  and `/harness:check` instead for a risky change, and says how findings are handled: reproduce each
  before changing anything, fix every real one in this change with none deferred to later work,
  reject the rest in one sentence each.

"No other criterion" is read as: no sentence of the flow text ties a pull request to a spec or a
ticket (the criterion ADR 0005 replaces), and every sentence that says which change arrives as, gets
or needs a pull request sits in the block that states the one criterion."""
import re

from ownbranch import (CHECK_CMD, CRITERION, FINDINGS, FLOW, MAIN_BRANCH, MERGE_BASE, POCOCK, PR, RISKS, SPEC_PR,
                       best, blocks, missing, sentences, short, with_all)


def test_flow_states_one_criterion_for_a_branch_and_a_pull_request():
    bs = blocks(FLOW.read_text())
    stated = [b for b in bs if not missing(b, CRITERION)]
    if not stated:
        near, gaps = best(with_all(bs, PR) or bs, CRITERION)
        assert False, (f"the flow text does not state #16's one criterion in one place; the nearest block lacks "
                       f"{gaps}:\n  {short(near or '', 500)}")

    tied = [s for b in bs for s in sentences(b) if re.search(SPEC_PR, s, re.I)]
    assert not tied, f"the flow text still ties a pull request to a spec or a ticket: {tied}"

    arrives = r"\b(?:arrives?|comes?|goes|lands?|gets?|needs?|requires?|merits?)\b"
    other = [s for b in bs if b not in stated for s in sentences(b)
             if re.search(PR, s) and re.search(arrives, s, re.I)]
    assert not other, f"the flow text keeps another criterion for a pull request: {other}"


def test_flow_review_line_keeps_the_review_and_says_how_findings_are_handled():
    lines = with_all(blocks(FLOW.read_text()), POCOCK, r"\breview")
    assert lines, "the flow text has no review line naming `/mattpocock-skills:code-review`"
    checks = {
        # kept
        "`/mattpocock-skills:code-review` against the merge-base": rf"{POCOCK}[^.;]*?(?:{MERGE_BASE})",
        "with the main branch": MAIN_BRANCH,
        "`/harness:check` instead for a risky change": CHECK_CMD,
        **{f"a risky change touches {k}": v for k, v in RISKS.items()},
        # #14
        **FINDINGS,
    }
    near, gaps = best(lines, checks)
    assert not gaps, f"the flow text's review line lacks: {gaps}\n  {short(near or '', 600)}"

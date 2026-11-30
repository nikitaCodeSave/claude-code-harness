"""#6, criterion 5: the review base and the `/harness:check` base are the merge-base with the main
branch.

The base, from #2 (user story 22): the merge-base with the main branch, so review works when no spec
commit exists — in `/harness:start` and in `/harness:check`. #13 keeps it.

#6 also pinned here which review `/harness:start` chooses: `/mattpocock-skills:code-review` when
`CODING_STANDARDS.md` exists, the built-in `/code-review` when it does not. ADR 0004 retired that
fork for one review in every project, so its test is deleted; the review `/harness:start` routes to
is `one-review-coding-standards/test_one_review.py`.

These read the two commands' text: it is what the model running them decides by."""
import re

from routes import CHECK, START, blocks, body, with_all

MERGE_BASE = r"merge-base|merge base"
MAIN = r"\bmain\b|\bdefault branch\b"


def test_start_takes_the_review_base_as_the_merge_base_with_the_main_branch():
    hits = with_all(blocks(body(START)), r"\breview", MERGE_BASE, MAIN)
    assert hits, "/harness:start does not take the review base as the merge-base with the main branch"


def test_check_takes_its_base_as_the_merge_base_with_the_main_branch():
    hits = with_all(blocks(body(CHECK)), r"\bbase\b", MERGE_BASE, MAIN)
    assert hits, "/harness:check does not take its base as the merge-base with the main branch"


def test_check_no_longer_takes_its_base_from_the_spec_commit():
    text = " ".join(body(CHECK).split())
    stale = re.findall(r"[^.]*\b(?:commit that added the spec|parent of the commit)\b[^.]*", text, re.I)
    assert not stale, f"/harness:check still takes its base from the commit that added the spec: {stale}"

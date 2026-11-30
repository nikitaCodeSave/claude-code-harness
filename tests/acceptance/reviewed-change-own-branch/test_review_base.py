"""#16, *Commands*: no kit text names a review base other than the merge-base with the main branch.

Kit text is what the plugin ships (`ownbranch.kit_text`). A review base is named where a sentence
about a review — the word, `/mattpocock-skills:code-review` or `/harness:check` — says what the review
reads from: a base, a commit it starts from, `HEAD`. ADR 0005 names the alternatives it rejected,
which are the ones a rewrite would reach for: the commit the work started from (the parent of the
first commit that references the issue, the commit that added the spec or the tests) and the working
tree against `HEAD`. A sentence that also names the merge-base is the merge-base being named, and
`/harness:check`'s "unless $ARGUMENTS names one" leaves the base to the owner without naming another
(#16: `/harness:check` keeps its prompt).

This criterion is already true at the commit these tests were written on; the test holds the build
to it — the ticket route's workaround in this repository is an explicit base, the tests commit."""
import re

from ownbranch import CHECK_CMD, MERGE_BASE, POCOCK, all_sentences, kit_text, rel, short

ABOUT_REVIEW = rf"\breview|{POCOCK}|{CHECK_CMD}"
OTHER_BASE = (r"\bcommit that added\b|\bparent of the (?:first )?commit\b|\b(?:tests?|spec) commit\b"
              r"|\bfirst commit that references\b|\bcommit the (?:work|change) started from\b"
              r"|\bHEAD[~^]|\b(?:against|since|from|base(?: is)?:?)\s+`?HEAD\b(?![~^])|\bgit diff HEAD\b"
              r"|\b(?:review|diff) base is (?!the merge-base)")


def test_no_kit_text_names_a_review_base_other_than_the_merge_base():
    hits = [f"{rel(p)}: {short(s)}" for p in kit_text() for s in all_sentences(p.read_text())
            if re.search(ABOUT_REVIEW, s, re.I) and re.search(OTHER_BASE, s, re.I)
            and not re.search(MERGE_BASE, s, re.I)]
    assert not hits, (f"{len(hits)} place(s) in kit text name a review base other than the merge-base with the "
                      "main branch:\n  " + "\n  ".join(hits))

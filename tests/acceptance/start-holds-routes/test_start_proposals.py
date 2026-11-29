"""#6, criteria 3 and 4: what `/harness:start` proposes besides the next command.

Criterion 3: a periodic review is proposed only when an open `harness` issue has at least one
comment and no work is in progress.

Criterion 4: translation is proposed first when the marker is missing or the old block is present.
#6's comment: the old block is recognised the way the hook recognises it — a heading line
`## How we work` or `## Project knowledge` in the `CLAUDE.md` with the marker — so that
`/harness:start` and the hook agree on when a project still needs translation. Terms are the
glossary's: the **marker** is a line `<!-- harness -->`; **translation** moves a project onto the
current kit.

These read the command's text: it is what the model running `/harness:start` decides by."""
import re

from routes import START, blocks, body, with_all


def start_blocks() -> list[str]:
    return blocks(body(START))


# --- criterion 3 ------------------------------------------------------------------------------

def test_a_periodic_review_is_proposed_on_a_commented_open_harness_issue_with_no_work_in_progress():
    hits = with_all(
        start_blocks(),
        r"\breview\b",
        r"\bharness\b",
        r"\bissues?\b",
        r"\bopen\b",
        r"at least one comment|one or more comments|(?:has|have|with|carr\w*) (?:a |any )?comments?\b|\bcommented\b",
        r"no (?:work|task|ticket|spec|change)s? (?:is |are )?(?:in progress|in flight|open)"
        r"|nothing (?:is )?(?:in progress|in flight|open)|no open work|not in progress",
    )
    assert hits, ("/harness:start does not propose a periodic review conditioned on an open `harness` "
                  "issue with at least one comment and no work in progress")


# --- criterion 4 ------------------------------------------------------------------------------

MARKER = r"<!-- harness -->|\bmarker\b"
MISSING = r"\bmissing\b|\babsent\b|\bno\b|\bwithout\b|\blacks?\b|\bis not\b|\bisn't\b|\bnot (?:there|set|present)\b"
OLD_BLOCK = r"old (?:kit )?block|How we work[\s\S]*Project knowledge|Project knowledge[\s\S]*How we work"
FIRST = r"\bfirst\b|\bbefore (?:anything|any|every|other|the rest|routing)|\bahead of\b|\bprecedence\b|\bprecedes?\b"


def translation_blocks() -> list[str]:
    return with_all(start_blocks(), r"\btranslat")


def test_translation_is_proposed_first_when_the_marker_is_missing_or_the_old_block_is_present():
    hits = with_all(translation_blocks(), MARKER, MISSING, OLD_BLOCK, FIRST)
    assert hits, ("/harness:start does not propose translation first when the marker is missing "
                  f"or the old kit block is present (blocks naming translation: {translation_blocks()})")


def test_the_old_block_is_recognised_by_either_heading_as_the_hook_does():
    named = with_all(translation_blocks(), r"How we work", r"Project knowledge")
    assert named, ("/harness:start does not name the headings `## How we work` and `## Project knowledge` "
                   "by which the hook recognises the old kit block")
    either = [b for b in named if re.search(
        r"How we work[`*]*\s*(?:heading\s*)?(?:or|/)\s*[`*#\s]*Project knowledge"
        r"|Project knowledge[`*]*\s*(?:heading\s*)?(?:or|/)\s*[`*#\s]*How we work"
        r"|\beither\b|\bany of\b|\bone of\b", b, re.I)]
    assert either, f"/harness:start does not treat either heading alone as the old kit block, as the hook does: {named}"

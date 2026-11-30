"""#11, *How new work starts*: `/harness:start` recommends grilling and never requires it.

- `/harness:start`'s answer has an optional line under *Next*, used only when the next step is new
  work. It recommends `/grill-with-docs <idea>`, then `/harness:task` in the same session, when the
  ask and its fixed interface cannot yet be stated in one message. *Next* stays a single command.
- Its fork for new work carries the same criterion: an ask and its fixed interface stated in one
  message → `/harness:task`; otherwise `/grill-with-docs` first. The fork is the one #10 names, "the
  'resolves in conversation' fork", found as #6's tests find it.

"Under *Next*": the line is nested in the *Next* item of the answer, or is the item right after it.
That *Next* stays a single command is already true at the commit these tests were written on; it is
asserted first in the test of the line that could break it.

These read the command's text: it is what the model reads when `/harness:start` is typed."""
import re

from kittexts import (CANNOT_YET, INTERFACE, ONE_MESSAGE, START, blocks, body, cmd, in_order, with_all)

GRILL = cmd("/grill-with-docs")
TASK = cmd("/harness:task")
ANSWER_ITEM = r"^[-*+]\s+\*\*(?:Where you are|Next|Then|Harness review)\*\*"
NEW_WORK = r"\bnew (?:work|change|task|feature)s?\b|\bsomething new\b"
OPTIONAL = r"\boptional\w*\b|\bonly (?:when|if)\b|\bleave (?:it|this|the line) out\b|\bomit"
# "start with `/grill-with-docs`", "`/grill-with-docs` first", "`/grill-with-docs <idea>`, then `/harness:task`"
GRILL_FIRST = (r"/grill-with-docs[^.;→]{0,80}\b(?:first|before|then)\b"
               r"|\b(?:first|start\w* with|begin\w* with)\b[^.;→]{0,40}/grill-with-docs")


def start_blocks() -> list[str]:
    return blocks(body(START))


def under_next() -> tuple[str, list[str]]:
    """The *Next* item of the answer, and what is under it: the item itself (with what is nested in
    it) and the item right after it unless that is another field of the answer."""
    bs = start_blocks()
    i = next((i for i, b in enumerate(bs) if re.match(r"^[-*+]\s+\*\*Next\*\*", b)), None)
    assert i is not None, "/harness:start's answer has no **Next** item"
    out = [bs[i]]
    if i + 1 < len(bs) and not re.match(ANSWER_ITEM, bs[i + 1]):
        out.append(bs[i + 1])
    return bs[i], out


def test_the_answer_has_an_optional_grill_line_under_next_for_new_work():
    nxt, candidates = under_next()
    # kept: Next stays a single command
    assert re.search(r"\b(?:single|one) command\b", nxt, re.I), f"*Next* is no longer a single command: {nxt}"

    lines = [c for c in candidates if re.search(GRILL, c)]
    assert lines, f"nothing under *Next* recommends `/grill-with-docs`: {candidates}"
    checks = {
        "`/grill-with-docs <idea>`, with its argument": GRILL + r"\s*<[^>]+>",
        "then `/harness:task`": lambda t: in_order(t, GRILL, TASK),
        "in the same session": r"\b(?:same|this) session\b",
        "when the ask and its fixed interface": INTERFACE,
        "cannot yet be stated": CANNOT_YET,
        "in one message": ONE_MESSAGE,
        "used only when the next step is new work": lambda t: bool(re.search(NEW_WORK, t, re.I))
        and bool(re.search(OPTIONAL, t, re.I)),
    }
    best = []
    for line in lines:
        gaps = [name for name, c in checks.items() if not (c(line) if callable(c) else re.search(c, line, re.I))]
        if not gaps:
            return
        best.append((gaps, line))
    gaps, line = min(best, key=lambda g: len(g[0]))
    assert not gaps, f"the line under *Next* lacks: {gaps}\n  {line}"


def fork_for_new_work(bs: list[str]) -> list[str]:
    """The "resolves in conversation" fork, as #6's tests find it."""
    return [b for b in bs if re.search(r"(?:resolv|answer)\w*[^.;]{0,60}\bconversation\b"
                                       r"|\bconversation\b[^.;]{0,60}(?:resolv|answer)\w*", b, re.I)]


def test_the_fork_for_new_work_carries_the_same_criterion():
    forks = with_all(fork_for_new_work(start_blocks()), TASK, GRILL)
    assert forks, "/harness:start has no 'resolves in conversation' fork naming `/harness:task` and `/grill-with-docs`"
    checks = {
        "an ask and its fixed interface": INTERFACE,
        "stated in one message": ONE_MESSAGE,
        "otherwise": r"\botherwise\b|\belse\b|\bunless\b|\bif not\b|" + CANNOT_YET,
        "`/grill-with-docs` first": GRILL_FIRST,
    }
    best = []
    for fork in forks:
        gaps = [name for name, c in checks.items() if not re.search(c, fork, re.I)]
        if not gaps:
            return
        best.append((gaps, fork))
    gaps, fork = min(best, key=lambda g: len(g[0]))
    assert not gaps, f"the fork for new work lacks: {gaps}\n  {fork}"

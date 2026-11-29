"""#6, criterion 5: the review is chosen by whether `CODING_STANDARDS.md` exists; the review base
and the `/harness:check` base are the merge-base with the main branch.

The choice, from #2 (user story 15): `/mattpocock-skills:code-review` if `CODING_STANDARDS.md`
exists, the built-in `/code-review` if not, `/harness:check` for risky changes. The base, from #2
(user story 22): the merge-base with the main branch, so review works when no spec commit exists —
in `/harness:start` and in `/harness:check`.

These read the two commands' text: it is what the model running them decides by."""
import re

from routes import CHECK, START, blocks, body, cmd, with_all

POCOCK = cmd("/mattpocock-skills:code-review")
BUILTIN = cmd("/code-review")
NEGATION = (r"\bno\b|\bnot\b|\bnone\b|\bwithout\b|\babsent\b|\bmissing\b|\botherwise\b|\belse\b|\blacks?\b"
            r"|\bisn't\b|\bdoesn't\b|\bdoes not\b")
MERGE_BASE = r"merge-base|merge base"
MAIN = r"\bmain\b|\bdefault branch\b"


REVIEWS = re.compile("|".join((POCOCK, BUILTIN, cmd("/harness:check"))))


def contexts(block: str, command: str) -> list[str]:
    """For each mention of `command` in `block`: the words that condition it — its own piece and the
    pieces before it in the same sentence back to the previous review command. Pieces are cut at
    commas and before each review command; sentences at `;` and sentence ends; file names stay whole."""
    masked = re.sub(r"(\w)\.(md|sh|json)\b", r"\1_\2", block)
    out = []
    for sentence in re.split(r";|(?<=[.!?])\s+", masked):
        cuts = sorted({0, len(sentence)} | {m.start() for m in REVIEWS.finditer(sentence)}
                      | {m.end() for m in re.finditer(",", sentence)})
        pieces = [sentence[a:b] for a, b in zip(cuts, cuts[1:])]
        for i, piece in enumerate(pieces):
            if not re.match(command, piece):
                continue
            ctx = [piece]
            for before in reversed(pieces[:i]):
                if REVIEWS.search(before):
                    break
                ctx.insert(0, before)
            out.append("".join(ctx))
    return out


# "..., `/mattpocock-skills:code-review` if there is": the file is named once, earlier in the block
ELLIPTIC = r"\b(?:if|when) (?:there is|there's|it does|it exists|it has one|present|so)\b"


def chosen_by_coding_standards(block: str) -> bool:
    pocock_ok = any(not re.search(NEGATION, c, re.I)
                    and ("CODING_STANDARDS" in c or (re.search(ELLIPTIC, c, re.I) and "CODING_STANDARDS" in block))
                    for c in contexts(block, POCOCK))
    builtin_ok = any(re.search(NEGATION, c, re.I) for c in contexts(block, BUILTIN))
    return pocock_ok and builtin_ok


def test_start_chooses_the_review_by_whether_coding_standards_exists():
    named = with_all(blocks(body(START)), "CODING_STANDARDS", POCOCK, BUILTIN)
    assert named, ("/harness:start does not route the review by `CODING_STANDARDS.md` between "
                   "`/mattpocock-skills:code-review` and the built-in `/code-review`")
    chosen = [b for b in named if chosen_by_coding_standards(b)]
    assert chosen, ("/harness:start names both reviews but not `/mattpocock-skills:code-review` when "
                    f"`CODING_STANDARDS.md` exists and the built-in `/code-review` when it does not: {named}")
    risky = with_all(blocks(body(START)), cmd("/harness:check"),
                     r"secur|migration|parser|invariant|expensive|risk")
    assert risky, "/harness:start no longer routes a risky change to `/harness:check`"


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

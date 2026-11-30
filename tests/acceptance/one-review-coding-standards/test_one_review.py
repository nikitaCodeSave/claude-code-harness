"""#13, *One review*, and the flow text's half of *Who writes `CODING_STANDARDS.md`*.

- The flow text names one review for a substantive diff: `/mattpocock-skills:code-review`, or
  `/harness:check` instead for a change that touches security, migrations, parsers, invariants or
  anything expensive if wrong.
- `/harness:start` routes a finished, unreviewed change to `/mattpocock-skills:code-review <review
  base>`, or to `/harness:check` for a risky change.
- No shipped text chooses the review by whether `CODING_STANDARDS.md` exists, and none routes an
  ordinary review to the built-in `/code-review`.
- The setup skill's §2 row for `CODING_STANDARDS.md` says what the file holds and when it is created
  (the first settled judgement call, never empty), not that it decides the review; §4 sends the
  judgement calls `/mattpocock-skills:code-review` checks against to `CODING_STANDARDS.md`, not "any
  review".

What #13 keeps is asserted first in the test it belongs to, so a rewrite that drops it fails while
the test still fails now on what #13 changes: the flow text's "a mechanical rule becomes a test,
check or linter rule; a judgement call goes to `CODING_STANDARDS.md`"; the setup skill naming the
built-in `/code-review` where it says what reads `REVIEW.md`. The review base staying the merge-base
with the main branch is `start-holds-routes/test_review_base.py`, whose tests of the base stay."""
import re

from onereview import (BUILTIN, CHECK_CMD, CS, FLOW, JUDGEMENT, POCOCK, RISKS, SETUP, START, blocks, body,
                       decides_review, missing, rel, review_conditions, section, sentences, shipped, short,
                       table_rows, with_all)


def chooses(block: str) -> list[str]:
    """What in `block` chooses the review by whether `CODING_STANDARDS.md` exists."""
    found = review_conditions(block) + [s for s in sentences(block) if decides_review(s)]
    return list(dict.fromkeys(found))


# --- the flow text ------------------------------------------------------------------------------

def test_flow_names_one_review_for_a_substantive_diff():
    bs = blocks(FLOW.read_text())

    # kept: a mechanical rule becomes a test, check or linter rule; a judgement call goes to the file
    kept = [b for b in bs
            if re.search(r"\bmechanical\b[^.;]*\btests?\b[^.;]*\bchecks?\b[^.;]*\blint", b, re.I)
            and re.search(rf"{JUDGEMENT}[^.;]*{CS}", b, re.I)]
    assert kept, ("the flow text no longer says that a mechanical rule becomes a test, check or linter rule "
                  "and a judgement call goes to `CODING_STANDARDS.md`")

    named = with_all(bs, POCOCK, r"\breview")
    assert named, "the flow text names no review with `/mattpocock-skills:code-review`"
    problems = {}
    for b in named:
        gaps = missing(b, {
            "for a substantive diff": r"\bsubstantive\b|\bordinary\b|\bnon-trivial\b",
            "`/harness:check` instead": CHECK_CMD,
            **{f"for a change that touches {k}": v for k, v in RISKS.items()},
            "no built-in `/code-review` beside it": lambda t: not re.search(BUILTIN, t),
            "not chosen by whether `CODING_STANDARDS.md` exists": lambda t: not chooses(t),
        })
        if not gaps:
            return
        problems[short(b)] = gaps
    assert False, ("the flow text does not name one review for a substantive diff — "
                   "`/mattpocock-skills:code-review`, or `/harness:check` instead for a risky change:\n  "
                   + "\n  ".join(f"{gaps}: {b}" for b, gaps in problems.items()))


# --- /harness:start -----------------------------------------------------------------------------

UNREVIEWED = r"\bnot (?:yet )?reviewed\b|\bunreviewed\b|\bwithout (?:a |its )?review\b|\bno review yet\b"
FINISHED = r"\bfinish|\bdone\b|\bcomplete"


def test_start_routes_a_finished_unreviewed_change_to_one_review():
    routes = with_all(blocks(body(START)), UNREVIEWED, FINISHED)
    assert routes, "/harness:start has no route for a finished, unreviewed change"
    problems = {}
    for b in routes:
        gaps = missing(b, {
            "`/mattpocock-skills:code-review <review base>`": POCOCK + r"`?\s*`?<review base>",
            "`/harness:check` for a risky change": CHECK_CMD,
            **{f"for a change that touches {k}": v for k, v in RISKS.items()},
            "no built-in `/code-review`": lambda t: not re.search(BUILTIN, t),
            "not chosen by whether `CODING_STANDARDS.md` exists": lambda t: not chooses(t),
        })
        if not gaps:
            return
        problems[short(b, 400)] = gaps
    assert False, ("/harness:start does not route a finished, unreviewed change to "
                   "`/mattpocock-skills:code-review <review base>`, or `/harness:check` for a risky one:\n  "
                   + "\n  ".join(f"{gaps}: {b}" for b, gaps in problems.items()))


# --- shipped text as a whole --------------------------------------------------------------------

def test_no_shipped_text_chooses_the_review_by_whether_coding_standards_exists():
    hits = [f"{rel(p)}: {short(s)}" for p in shipped() for b in blocks(p.read_text()) for s in chooses(b)]
    assert not hits, (f"{len(hits)} place(s) in shipped text choose the review by whether "
                      "`CODING_STANDARDS.md` exists:\n  " + "\n  ".join(hits))


def test_no_shipped_text_routes_an_ordinary_review_to_the_builtin_code_review():
    # kept: the setup skill names the built-in `/code-review` where it says what reads `REVIEW.md`
    kept = [b for b in blocks(SETUP.read_text()) if re.search(BUILTIN, b) and "REVIEW.md" in b]
    assert kept, ("the setup skill no longer names the built-in `/code-review` where it says what reads "
                  "`REVIEW.md`")

    hits = [f"{rel(p)}: {short(b)}" for p in shipped() for b in blocks(p.read_text())
            if re.search(BUILTIN, b) and not (p == SETUP and "REVIEW.md" in b)]
    assert not hits, (f"{len(hits)} place(s) in shipped text name the built-in `/code-review` other than "
                      "where the setup skill says what reads `REVIEW.md`:\n  " + "\n  ".join(hits))


# --- the setup skill ----------------------------------------------------------------------------

def setup_section(n: int) -> str:
    s = section(SETUP.read_text(), rf"^##\s+{n}\b")
    assert s, f"{rel(SETUP)} has no §{n}"
    return s


def test_setup_s2_row_says_what_the_file_holds_and_when_it_is_created():
    rows = table_rows(setup_section(2), CS)
    assert rows, "§2 of the setup skill has no row for `CODING_STANDARDS.md`"
    row = rows[0]
    gaps = missing(row, {
        "what it holds: judgement calls": JUDGEMENT,
        "created": r"\bcreat",
        "when the first judgement call is settled": lambda t: bool(re.search(r"\bfirst\b", t, re.I)
                                                                and re.search(r"\bsettl", t, re.I)),
        "never empty": r"\bnever empty\b|\bnot (?:left )?empty\b|\bno empty\b",
        "not that it decides the review": lambda t: not any(decides_review(s) for s in sentences(t))
                                                    and not re.search(r"\bwhich review\b", t, re.I),
    })
    assert not gaps, f"§2's row for `CODING_STANDARDS.md` lacks: {gaps}\n  {row}"


def test_setup_s4_sends_the_judgement_calls_pocock_checks_against_to_coding_standards():
    ss = [s for b in blocks(setup_section(4)) for s in sentences(b)]
    anyreview = [s for s in ss if re.search(r"\bany review\b", s, re.I)]
    assert not anyreview, f"§4 still sends the judgement calls of \"any review\" to `CODING_STANDARDS.md`: {anyreview}"
    sent = with_all(ss, JUDGEMENT, POCOCK, CS)
    assert sent, ("§4 does not say that the judgement calls `/mattpocock-skills:code-review` checks against go "
                  "to `CODING_STANDARDS.md`:\n  " + "\n  ".join(s for s in ss if CS in s))

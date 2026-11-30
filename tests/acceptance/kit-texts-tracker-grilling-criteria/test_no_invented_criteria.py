"""#11, *Specs without acceptance criteria*: `/harness:tests` never invents them.

- `/harness:start` routes a half-built spec to `/harness:tests` only when the spec has acceptance
  criteria; otherwise it routes to `/to-tickets`.
- `/harness:tests`, when its ticket or spec has no acceptance criteria, writes no tests and says so.
  For a spec from `/to-spec`, it names `/to-tickets`.

The route may be one item with both branches or one item per branch; either is read.

These read the commands' text: it is what the model reads when they are typed."""
import re

from kittexts import ACCEPTANCE_CRITERIA, START, TESTS, blocks, body, cmd, flat, with_all

HALF_BUILT = r"\bhalf[- ]built\b|\bpart(?:ly|ially) built\b|\bleft (?:unfinished|incomplete)\b"
# "no acceptance criteria", "has none"; on a route's second branch also "without them", "otherwise"
NO_CRITERIA_STATED = (r"\b(?:no|without|lacks?|lacking)\b[^.;→]{0,30}" + ACCEPTANCE_CRITERIA
                      + r"|" + ACCEPTANCE_CRITERIA + r"[^.;→]{0,30}\b(?:missing|absent)\b|\bha(?:s|ve) none\b")
NO_CRITERIA = NO_CRITERIA_STATED + r"|\bwithout (?:them|any)\b|\botherwise\b|\belse\b"
WRITES_NO_TESTS = (r"\b(?:write|writes|writing|create|add)\s+no\s+tests\b|\bno tests\b"
                   r"|\b(?:don't|do not|never)\s+(?:write|create|add|invent)\b|\bwrite nothing\b|\bstop\b")
SAYS_SO = r"\bsay so\b|\bsays so\b|\bsay that\b|\btell me\b|\breport\b|\bsay which\b"


def test_start_routes_a_half_built_spec_to_tests_only_with_acceptance_criteria():
    bs = blocks(body(START))
    to_tests = with_all(bs, HALF_BUILT, cmd("/harness:tests"))
    assert to_tests, "/harness:start no longer routes a half-built spec to `/harness:tests`"
    unconditional = [b for b in to_tests if not re.search(ACCEPTANCE_CRITERIA, b, re.I)]
    assert not unconditional, ("/harness:start routes a half-built spec to `/harness:tests` without asking "
                               f"whether it has acceptance criteria: {unconditional}")
    to_tickets = with_all(bs, HALF_BUILT, cmd("/to-tickets"), NO_CRITERIA)
    assert to_tickets, ("/harness:start does not route a half-built spec without acceptance criteria to "
                        f"`/to-tickets`: {to_tests}")


def test_tests_writes_no_tests_and_says_so_when_there_are_no_acceptance_criteria():
    hits = with_all(blocks(body(TESTS)), ACCEPTANCE_CRITERIA, NO_CRITERIA_STATED, WRITES_NO_TESTS, SAYS_SO)
    assert hits, ("/harness:tests does not write no tests and say so when its ticket or spec has no acceptance "
                  "criteria:\n  " + flat(body(TESTS)))


def test_tests_names_to_tickets_for_a_spec_from_to_spec():
    hits = with_all(blocks(body(TESTS)), cmd("/to-spec"), cmd("/to-tickets"))
    assert hits, "/harness:tests does not name `/to-tickets` for a spec from `/to-spec`:\n  " + flat(body(TESTS))

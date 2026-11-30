"""#16, *Commands* (all but `/harness:wrap`, which is `test_wrap.py`).

- `/harness:task`, on the main branch, creates the change's branch after the spec is in the tracker and
  before the build; after "done" it commits the build on that branch with a message that references
  the spec's issue.
- `/harness:tests`, on the main branch, creates the ticket's branch before it commits the tests.
- `/harness:bugfix`, on the main branch, creates the branch before the failing test, and commits the
  fix on it.
- `/harness:build` builds and commits on its ticket's branch.
- Every command that creates a branch names it `<issue>-<slug>` (`<feature>` for `.scratch/`), uses a
  non-main branch already checked out as is, and defers to a branch convention the project's
  `CLAUDE.md` names.
- `/harness:start` has no "not committed" route: finished and reviewed work goes to `/harness:wrap`.
  Its route for a finished, unreviewed change carries the same handling of findings as the flow text.

Order ("after the spec is in the tracker and before the build", "before it commits the tests",
"before the failing test") is read either from the sentence that creates the branch, which may say
it ("before you build"), or from where that sentence stands among the command's sentences. A
command's own prompt that #16 keeps is asserted first, so a rewrite that drops it fails while the
test still fails now on what #16 changes."""
import re

import pytest

from ownbranch import (BUGFIX, BUILD, FINDINGS, NAMING, ON_MAIN, START, TASK, TESTS, WRAP_CMD, all_sentences, best,
                       blocks, body, commands, creation_sentences, missing, position, rel, short, with_all)


def created_on_main(path) -> list[str]:
    """The sentences of a command that create a branch when the session is on the main branch."""
    made = creation_sentences(body(path))
    assert made, f"{rel(path)} creates no branch"
    on_main = [s for s in made if re.search(ON_MAIN, s, re.I)]
    assert on_main, f"{rel(path)} creates a branch, but not on the condition that the session is on the main branch: {made}"
    return on_main


def stands(path, creation: list[str], after: str | None, before: str | None, says: str) -> bool:
    """Some creation sentence says the order itself (`says`), or stands after the first sentence
    matching `after` and before the first matching `before`."""
    if any(re.search(says, s, re.I) for s in creation):
        return True
    sents = all_sentences(body(path))
    lo = position(sents, after, exclude=r"\bbranch\b") if after else -1
    hi = position(sents, before, exclude=r"\bbranch\b") if before else len(sents)
    if lo is None or hi is None:
        return False
    return any(lo < i < hi for i, s in enumerate(sents) if s in creation)


# --- /harness:task -------------------------------------------------------------------------------

TRACKER_WRITE = r"\b(?:write|writes|written|file|files|post|posts|put|puts)\b[^.;]*\btracker\b|\bspec is in the tracker\b"
BUILD_STEP = r"\bbuild (?:it|the change|the spec|what)\b|\bthen build\b"
DONE = r"\bdone\b"


def test_task_creates_the_branch_after_the_spec_is_in_the_tracker_and_before_the_build():
    text = body(TASK)
    # kept: the spec goes to the tracker, and the build follows in the same session
    assert re.search(TRACKER_WRITE, text, re.I), "/harness:task no longer writes the spec to the tracker"
    assert re.search(BUILD_STEP, text, re.I), "/harness:task no longer builds the change"

    creation = created_on_main(TASK)
    said = r"\b(?:after|once)\b[^.;]*?\b(?:spec|tracker)\b[^.;]*?\bbefore\b[^.;]*?\bbuild"
    assert stands(TASK, creation, TRACKER_WRITE, BUILD_STEP, said), (
        "/harness:task does not create the branch after the spec is in the tracker and before the build:\n  "
        + "\n  ".join(creation))


def test_task_commits_the_build_on_that_branch_after_done_referencing_the_spec_issue():
    sents = all_sentences(body(TASK))
    done = position(sents, r"\bdone means\b|\bdone\b", exclude=r"\bcommit")
    assert done is not None, "/harness:task no longer says what done means"
    commits = [(i, s) for i, s in enumerate(sents) if re.search(r"\bcommit", s, re.I)]
    assert commits, "/harness:task commits nothing"
    checks = {
        "after done": lambda s: next(i for i, x in commits if x == s) > done or bool(re.search(DONE, s, re.I)),
        "the build": r"\bbuild\b|\bthe change\b|\bthe work\b|\bit\b",
        "on that branch": r"\bbranch\b|\bon it\b|\bthere\b",
        "a message": r"\bmessage\b",
        "that references the spec's issue": r"\bissue\b|#N\b|#<|#\d",
    }
    near, gaps = best([s for _, s in commits], checks)
    assert not gaps, f"/harness:task's commit lacks: {gaps}\n  {near}"


# --- /harness:tests ------------------------------------------------------------------------------

COMMIT_TESTS = r"\bcommit (?:them|the tests)\b"


def test_tests_creates_the_ticket_branch_before_it_commits_the_tests():
    # kept: the tests are committed on their own
    assert re.search(COMMIT_TESTS, body(TESTS), re.I), "/harness:tests no longer commits the tests"
    creation = created_on_main(TESTS)
    said = r"\bbefore\b[^.;]*?\bcommit"
    assert stands(TESTS, creation, None, COMMIT_TESTS, said), (
        "/harness:tests does not create the branch before it commits the tests:\n  " + "\n  ".join(creation))


# --- /harness:bugfix -----------------------------------------------------------------------------

FAILING_TEST = r"\bfailing (?:test|check)\b"


def test_bugfix_creates_the_branch_before_the_failing_test():
    # kept: reproduce with a failing test first, then fix and show the same test passing
    text = body(BUGFIX)
    assert re.search(FAILING_TEST, text, re.I) and re.search(r"\bsame test\b", text, re.I), \
        "/harness:bugfix no longer reproduces with a failing test and shows the same test passing"
    creation = created_on_main(BUGFIX)
    said = r"\bbefore\b[^.;]*?\b(?:failing|test|reproduc)"
    assert stands(BUGFIX, creation, None, FAILING_TEST, said), (
        "/harness:bugfix does not create the branch before the failing test:\n  " + "\n  ".join(creation))


def test_bugfix_commits_the_fix_on_the_branch():
    commits = with_all(all_sentences(body(BUGFIX)), r"\bcommit")
    assert commits, "/harness:bugfix commits nothing"
    on = with_all(commits, r"\bfix", r"\bbranch\b|\bon it\b|\bthere\b")
    assert on, f"/harness:bugfix does not commit the fix on the branch: {commits}"


# --- /harness:build ------------------------------------------------------------------------------

def test_build_builds_and_commits_on_its_ticket_branch():
    sents = all_sentences(body(BUILD))
    # kept: the tests stay untouched, and the build is committed
    assert with_all(sents, r"git diff --stat"), "/harness:build no longer shows the tests were left untouched"
    assert with_all(sents, r"\bcommit\b"), "/harness:build no longer commits the build"

    branch = with_all(sents, r"\bbranch\b")
    assert branch, "/harness:build names no branch"
    works = with_all(branch, r"\bticket|\$ARGUMENTS|\bits\b", r"\b(?:build|builds|work|works|on)\b")
    assert works, f"/harness:build does not build on its ticket's branch: {branch}"
    commits = [s for s in sents if re.search(r"\bcommit\b", s, re.I)
               and re.search(r"\bbranch\b|\bon it\b|\bthere\b", s, re.I)]
    said = with_all(sents, r"\bcommit\b")
    assert commits or with_all(works, r"\bcommit"), f"/harness:build does not commit on its ticket's branch: {said}"


# --- every command that creates a branch ---------------------------------------------------------

CREATORS = [TASK, TESTS, BUGFIX]


def creators() -> list:
    """The three commands ADR 0005 names, and any other command whose text creates a branch."""
    return sorted({*CREATORS, *(p for p in commands() if creation_sentences(body(p)))})


@pytest.mark.parametrize("path", creators(), ids=lambda p: p.parent.name)
def test_a_command_that_creates_a_branch_names_it_and_defers_to_the_project(path):
    text = body(path)
    assert creation_sentences(text), f"{rel(path)} creates no branch"
    gaps = missing(text, NAMING)
    assert not gaps, f"{rel(path)} creates a branch but lacks: {gaps}"


# --- /harness:start ------------------------------------------------------------------------------

NOT_COMMITTED = r"\bnot (?:yet )?committed\b|\buncommitted\b|\bnothing committed\b"
ROUTE = r"→|" + WRAP_CMD + r"|/harness:\w+|/mattpocock-skills:\w+"
UNREVIEWED = r"\bnot (?:yet )?reviewed\b|\bunreviewed\b|\bwithout (?:a |its )?review\b|\bno review yet\b"
FINISHED = r"\bfinish|\bdone\b|\bcomplete"


def test_start_has_no_not_committed_route():
    bs = blocks(body(START))
    # kept: finished and reviewed work goes to /harness:wrap
    reviewed = [b for b in with_all(bs, r"\bfinish", WRAP_CMD)
                if re.search(r"(?<!not )(?<!un)\breviewed\b", b, re.I)]
    assert reviewed, "/harness:start no longer routes finished and reviewed work to /harness:wrap"
    stale = [b for b in bs if re.search(ROUTE, b) and re.search(NOT_COMMITTED, b, re.I)]
    assert not stale, "/harness:start keeps a \"not committed\" route:\n  " + "\n  ".join(short(b) for b in stale)


def test_start_route_for_a_finished_unreviewed_change_handles_findings_as_the_flow_text_does():
    routes = with_all(blocks(body(START)), UNREVIEWED, FINISHED)
    assert routes, "/harness:start has no route for a finished, unreviewed change"
    near, gaps = best(routes, FINDINGS)
    assert not gaps, f"/harness:start's route for a finished, unreviewed change lacks: {gaps}\n  {short(near or '', 600)}"

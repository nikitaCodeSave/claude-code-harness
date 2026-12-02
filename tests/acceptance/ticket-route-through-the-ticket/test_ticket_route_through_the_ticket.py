"""#29: the ticket route through the ticket, merge commits by default, a case starts research.

The shipped texts are read as the model reads them: the flow text whole, a command's body without
its frontmatter. Each test checks a decision from the ticket, not a phrasing, and takes its expected
values from the ticket. `HARNESS_KIT` points the suite at another checkout, so it can be run against
the texts before #29 and seen failing.

Criteria with no test here (decision 6 of #29, and *A test holds after the next release*):
- Decision 10 in the docs; the README and the manual; `CHANGELOG.md`: they ask only for documents
  to be written or updated. Not automatable: checked at review against the ticket.
- Flow text, "no other flow line changes": a property of this change's diff, not of a state a later
  release keeps. Not automatable: checked at review with `git diff <merge-base> --
  plugins/harness/hooks/flow.md`.
- Smoke run: one headless run whose result is recorded in the pull request. Not automatable: checked
  at review against the pull request.
- Suites: the build's done gate, run there. `./evals/run.sh mech` already exits 0 at the commit
  these tests start from; a changed check's planted defect, `./evals/run.sh sessions` and
  `claude plugin validate .` are shown in the build.
"""
import os
import re
from pathlib import Path

KIT = Path(os.environ.get("HARNESS_KIT") or Path(__file__).resolve().parents[3])
PLUGIN = KIT / "plugins" / "harness"


def body(rel: str) -> str:
    text = (PLUGIN / rel).read_text()
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    return text


def flat(text: str) -> str:
    return " ".join(text.split())


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`*(\-\"])", flat(text)) if s]


def with_all(text: str, *patterns: str) -> list[str]:
    return [s for s in sentences(text) if all(re.search(p, s, re.I) for p in patterns)]


def paragraphs(text: str) -> list[str]:
    return [flat(p) for p in re.split(r"\n\s*\n", text) if p.strip()]


def bullets(text: str) -> list[str]:
    """Each list item with its continuation lines, flattened."""
    return [flat(b) for b in re.split(r"\n(?=\s*(?:- |\d+\. ))", text) if b.strip()]


def step(text: str, n: int) -> str:
    m = re.search(rf"(?ms)^{n}\. (.*?)(?=^\d\. |\Z)", text)
    assert m, f"no step {n}"
    return m.group(1)


def missing(text: str, wanted: dict[str, str]) -> list[str]:
    return [name for name, pattern in wanted.items() if not re.search(pattern, flat(text), re.I)]


FLOW = (PLUGIN / "hooks" / "flow.md").read_text()
TESTS, BUILD, WRAP, START = (body(f"skills/{c}/SKILL.md") for c in ("tests", "build", "wrap", "start"))


# --- /harness:wrap step 5: the merge method (decision 1) -----------------------------------------

def test_wrap_merges_with_a_merge_commit_named_in_words():
    s5 = step(WRAP, 5)
    assert re.search(r"\bmerge commit\b", flat(s5), re.I), "step 5 of /harness:wrap names no merge commit as its method"
    flags = re.findall(r"(?<![\w-])--(?:merge|squash|rebase)\b", WRAP)
    assert not flags, f"/harness:wrap names its merge method as a gh flag, not in words: {flags}"


def test_a_method_claude_md_names_wins():
    named = with_all(WRAP, r"\bCLAUDE\.md\b", r"\bmethod\b|\bsquash|\brebase")
    assert named, "/harness:wrap does not let a merge method the project's CLAUDE.md names win over the merge commit"


def test_with_no_remote_the_local_merge_is_a_merge_commit_too():
    local = [b for b in bullets(step(WRAP, 5)) if re.search(r"\bno remote\b", b, re.I)]
    assert local, "step 5 of /harness:wrap has no case for a project with no remote"
    assert any(re.search(r"\bmerge commit\b|--no-ff\b", b, re.I) for b in local), \
        f"with no remote, /harness:wrap's local merge is not a merge commit: {local}"


# --- /harness:tests: the red commit (decision 2) -------------------------------------------------

def test_tests_says_its_commit_fails_by_design():
    said = with_all(TESTS, r"\bcommit", r"\bfail|\bred\b", r"\bby design\b|\buntil\b[^.]*\bbuild")
    assert said, "/harness:tests does not say its commit fails by design until the build"


def test_tests_names_squash_merging_where_every_commit_must_be_green():
    green = with_all(TESTS, r"\bCLAUDE\.md\b", r"\bgreen\b|\bpass", r"\bsquash")
    assert green, "/harness:tests says nothing for a CLAUDE.md that requires every commit to be green " \
                  "and names no squash-merging"
    before = [p for p in paragraphs(TESTS) if re.search(r"\bsquash", p, re.I)
              and re.search(r"\bbefore\b[^.]*\bcommit", p, re.I)]
    assert before, "/harness:tests does not say it before committing"
    untouched = with_all(TESTS, r"\bCLAUDE\.md\b",
                         r"\b(?:not|never|no|without)\b[^.]*\b(?:edit|chang|modif|touch|rewrit)|\bunedited\b|\buntouched\b")
    assert untouched, "/harness:tests does not leave the project's CLAUDE.md unedited"


# --- /harness:tests: the table (decisions 3, 5, 6) -----------------------------------------------

def test_every_criterion_becomes_tests_except_one_no_test_can_check():
    hits = with_all(TESTS, r"\bcriteri",
                    r"\bexcept\b|\bno test can\b|\bnot automatable\b|\bcannot be (?:tested|checked|automated)\b")
    assert hits, "/harness:tests still turns every criterion into tests, with no place for one no test can check"


def test_a_test_of_a_missing_interface_may_fail_on_its_existence():
    hits = with_all(TESTS, r"\binterface\b", r"\bexist|\bmissing\b|\bnot yet\b|\babsent\b", r"\bfail")
    assert hits, "/harness:tests does not let a test of an interface that does not exist yet fail on its existence"


def test_the_table_comment_goes_on_the_ticket_with_three_rows_and_the_commit_id():
    assert with_all(TESTS, r"\bcomment\b", r"\bticket\b|\$ARGUMENTS"), \
        "/harness:tests posts no comment on the ticket"
    rows = missing(TESTS, {"already true": r"\balready true\b", "not automatable": r"\bnot automatable\b"})
    assert not rows, f"/harness:tests' table lacks the rows: {rows}"
    assert with_all(TESTS, r"\bcomment\b|\btable\b", r"\bcommit\b"), \
        "/harness:tests' table comment does not carry the commit id"
    assert with_all(TESTS, r"\.scratch", r"\bfile\b"), \
        "/harness:tests does not put the table in the ticket's file for a .scratch/ tracker"


def test_a_document_criterion_gets_no_test_and_its_row_names_the_review():
    none = with_all(TESTS, r"\bdocument", r"\bno test\b|\bnot automatable\b|\bwithout (?:a )?test|\bnot (?:a )?test")
    assert none, "/harness:tests does not leave a criterion that only asks for a document without a test"
    assert with_all(TESTS, r"\bdocument|\bnot automatable\b", r"\breview\b"), \
        "/harness:tests' row for a document criterion does not name the review"


# --- /harness:tests: the fix (decision 4) --------------------------------------------------------

def test_tests_fixes_only_the_tests_a_newer_build_stop_comment_names():
    state = with_all(TESTS, r"\bcomment\b", r"\bnewer\b|\blater\b|\bafter\b|\bsince\b|\bmore recent\b", r"\bcommit\b")
    assert state, "/harness:tests does not recognise a build stop comment newer than the last tests commit"
    only = with_all(TESTS, r"\bonly\b", r"\bcomment\b", r"\bfix")
    assert only, "/harness:tests does not fix only the tests the stop comment names"
    own = with_all(TESTS, r"\bfix",
                   r"\bown commit\b|\bcommit\b[^.]*\bon (?:its|their) own\b|\bseparate commit\b")
    assert own, "/harness:tests does not commit the fix on its own"


# --- /harness:build (decisions 3, 4, 5, 7) -------------------------------------------------------

def test_build_reads_the_ticket_with_its_comments():
    assert with_all(BUILD, r"\bcomments\b", r"\bread|\bwith\b"), "/harness:build does not read the ticket with its comments"


def test_build_breaks_each_behavior_once_then_restores_the_code():
    broken = [p for p in paragraphs(BUILD) if re.search(r"\bbreak", p, re.I) and re.search(r"\bbehavio", p, re.I)]
    assert broken, "/harness:build does not break the behaviors its tests check"
    steps = missing(" ".join(broken), {
        "once the tests pass": r"\bpass|\bgreen\b",
        "each behavior": r"\beach\b|\bevery\b",
        "its test fails": r"\bfail",
        "the code restored": r"\brestor|\bput (?:it|the code) back\b|\brevert|\bundo",
    })
    assert not steps, f"/harness:build's break step lacks: {steps}\n  {broken}"


def test_a_test_that_stays_green_or_looks_wrong_stops_the_build_with_a_ticket_comment():
    green = with_all(BUILD, r"\b(?:stays|remains|still)\b[^.]*\b(?:green|pass)", r"\bwrong\b|\bstop")
    assert green, "/harness:build does not treat a test that stays green after the break as wrong"
    stop = with_all(BUILD, r"\bstop", r"\bcomment\b")
    assert stop, "/harness:build does not stop on a wrong test with a comment on the ticket"
    assert re.search(r"\bwork around\b", BUILD, re.I), "/harness:build no longer forbids working around a wrong test"


def test_the_untouched_tests_check_runs_from_the_last_tests_commit():
    check = [p for p in paragraphs(BUILD) if re.search(r"git diff", p)]
    assert check, "/harness:build no longer shows the tests were left untouched"
    assert any(re.search(r"\b(?:last|latest|most recent|newest)\b[^.]*\bcommit", p, re.I) for p in check), \
        f"/harness:build's untouched-tests check does not run from the last commit /harness:tests made: {check}"


def test_the_code_does_not_know_the_tests():
    valid = with_all(BUILD, r"\bvalid inputs?\b")
    assert valid, "/harness:build does not make the code work for every valid input, not only for the tests"
    only = with_all(BUILD, r"\btest data\b|\bonly for (?:the tests|them)\b|\bspecial-cas|\bhard-?cod")
    assert only, "/harness:build does not keep test data and test-only branches out of the code"


# --- /harness:start (decision 4) -----------------------------------------------------------------

def test_start_routes_a_newer_build_stop_comment_to_tests():
    routed = [b for b in bullets(START) if re.search(r"\bcomment\b", b, re.I)
              and re.search(r"\bnewer\b|\blater\b|\bafter\b|\bsince\b|\bmore recent\b", b, re.I)
              and re.search(r"/harness:tests\b", b)]
    assert routed, "/harness:start does not route a build stop comment newer than the last tests commit " \
                   "to /harness:tests <ticket>"


# --- The flow text (decision 8) ------------------------------------------------------------------

def test_the_fix_item_adds_a_check_only_for_a_rule_that_holds_every_time():
    items = [b for b in bullets(FLOW) if b.startswith("- ")]
    fix = [b for b in items if re.search(r"\bgoes where it belongs\b", b)
           or (re.search(r"\bmechanical rule\b", b) and "CODING_STANDARDS.md" in b)]
    assert len(fix) == 1, f"the flow text has no single item for a fix the work turned up: {fix}"
    gaps = missing(fix[0], {
        "only": r"\bonly\b",
        "a rule that holds every time": r"\bevery time\b|\balways\b",
        "each check is upkeep": r"\bupkeep\b|\bmaintenance\b|\bmaintain",
    })
    assert not gaps, f"the flow text's fix item lacks: {gaps}\n  {fix[0]}"
    elsewhere = [b for b in items if b != fix[0] and re.search(r"\bupkeep\b", b, re.I)]
    assert not elsewhere, f"the upkeep condition is in an item other than the existing fix item: {elsewhere}"


# --- /harness:wrap step 4: observations (decision 9) ---------------------------------------------

def test_step_4_triggers_on_a_kit_instruction_that_could_not_be_followed_or_conflicted():
    s4 = step(WRAP, 4)
    gaps = missing(s4, {"could not be followed as written": r"\bas written\b", "conflicted with the project's rules": r"\bconflict"})
    assert not gaps, f"step 4 of /harness:wrap does not trigger on a kit instruction that {gaps}"


def test_step_4_files_four_sections():
    s4 = step(WRAP, 4)
    gaps = missing(s4, {
        "Kit text": r"\bkit text\b",
        "quoted": r"\bquot",
        "What happened": r"\bwhat happened\b",
        "How the owner resolved it": r"\bhow the owner resolved\b",
        "the rejected alternatives": r"\balternatives?\b|\brejected\b",
        "Proposed kit change": r"\bproposed (?:kit )?change\b",
        "not decided by the owner": r"\bnot decided by the owner\b",
    })
    assert not gaps, f"step 4 of /harness:wrap lacks: {gaps}"


def test_step_4_briefs_the_subagent_from_the_records_not_from_memory():
    s4 = step(WRAP, 4)
    gaps = missing(s4, {
        "the spec or ticket": r"\bspec\b|\bticket\b",
        "commit messages": r"\bcommit messages?\b",
        "committed files": r"\bcommitted files?\b|\bfiles?\b[^.]*\bcommitted\b",
        "not a summary from memory": r"\bmemory\b",
    })
    assert not gaps, f"step 4 of /harness:wrap does not brief the subagent from the session's records: {gaps}"

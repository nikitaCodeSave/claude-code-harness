"""#19, *Decisions* 1–8: a light path, the agent closes its own work, observations to the kit's
repository on opt-in, "done" without the whole suite, `CLAUDE.md` wins.

The shipped texts are read as the model reads them: the flow text whole, a command's body without
its frontmatter. Each test checks a decision from the ticket, not a phrasing. `HARNESS_KIT` points
the suite at another checkout, so it can be run against the texts before #19 and seen failing.
Setup's read-only probes (decision 8) are `evals/mech` M11.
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


def step(text: str, n: int) -> str:
    m = re.search(rf"(?ms)^{n}\. (.*?)(?=^\d\. |\Z)", text)
    assert m, f"no step {n}"
    return m.group(1)


FLOW = (PLUGIN / "hooks" / "flow.md").read_text()
TASK, BUILD, WRAP, START = (body(f"skills/{c}/SKILL.md") for c in ("task", "build", "wrap", "start"))
SETUP = body("skills/harness/SKILL.md")
NEGATION = r"\bnothing\b|\bno\b|\bnot\b|\bwithout\b|\bnever\b"


# Decision 1: the light path
def test_flow_draws_the_trivial_class_by_behavior():
    hits = with_all(FLOW, r"\btrivial\b", r"\bbehavio", r"\bmain branch\b", r"\bwithout (?:a )?review\b",
                    r"\bspec\b", r"/harness:wrap")
    assert hits, "the flow text does not send a change that leaves behavior as it is to the main branch, without a review, a spec or /harness:wrap"


def test_a_spec_only_when_the_interview_asked_something():
    for name, text in (("the flow text", FLOW), ("/harness:task", TASK)):
        spec = with_all(text, r"\b(?:if|when|only)\b", r"\binterview\b", r"\bask", r"\bspec\b")
        assert spec, f"{name} does not tie the spec to an interview that asked something"
        msg = with_all(text, r"\bcommit message\b", r"\bwhat and why\b")
        assert msg, f"{name} does not say the commit message carries what and why when there is no spec"


def test_task_sends_a_trivial_request_to_the_main_branch():
    hits = with_all(TASK, r"\btrivial\b", r"\bmain branch\b", r"\bno\b[^.]*\bspec\b")
    assert hits, "/harness:task does not commit a trivial request to the main branch without a spec"


# Decision 2: the agent does the tracker and gh work itself
def test_the_flow_text_asks_no_confirmation_for_closures_or_removals():
    pk = FLOW.split("## Project knowledge", 1)[1]
    asked = [s for s in with_all(pk, r"\bconfirm") if not re.search(NEGATION, s, re.I)]
    assert not asked, f"the flow text still waits for the owner's confirmation: {asked}"
    by_agent = with_all(pk, r"\b(?:closed|removed|closes|removes)\b", r"\bagent\b")
    assert by_agent, "the flow text does not say the agent closes and removes finished and dropped work itself"


def test_wrap_waits_for_no_confirmation():
    asked = [s for s in with_all(WRAP, r"\bconfirm") if not re.search(NEGATION, s, re.I)]
    assert not asked, f"/harness:wrap still waits for a confirmation: {asked}"


def test_wrap_opens_and_merges_the_pull_request():
    merges = with_all(WRAP, r"\bopens?\b[^.;]*\bpull request\b", r"\bmerges? it\b")
    assert merges, "/harness:wrap does not merge the pull request it opens"
    left = with_all(WRAP, r"\b(?:running|pending|failing)\b", r"\bopen\b", r"\breport\b")
    assert left, "/harness:wrap does not say what happens to a pull request whose checks have not passed"


def test_wrap_with_no_remote_merges_on_its_own():
    bullets = [b for b in re.split(r"\n\s*- ", WRAP) if re.search(r"\bno remote\b", b) and re.search(r"\bmerg", b)]
    assert bullets, "/harness:wrap has no case for a project with no remote"
    proposed = [b for b in bullets if re.search(r"\bpropos|\bconfirm", b, re.I)]
    assert not proposed, f"/harness:wrap, with no remote, still proposes the merge: {proposed}"


# Decision 3: observations go to the kit's repository, on opt-in
def test_wrap_files_observations_in_the_kit_repository_on_opt_in():
    s4 = step(WRAP, 4)
    assert re.search(r"claude-code-harness|\bkit's repository\b", s4), "step 4 does not file in the kit's repository"
    assert with_all(s4, r"\bCLAUDE\.md\b", r"\b(?:where|if|when|only)\b", r"\bkit's repository\b"), \
        "step 4 does not make filing depend on the project's CLAUDE.md opting in"
    assert re.search(r"\bbackground\b", s4), "step 4 does not hand the case to a background agent"
    assert re.search(r"\bwithout\b[^.]*\b(?:name|paths?|code)\b", s4, re.I), \
        "step 4 does not leave the project's name, paths and code out of the issue"
    assert not re.search(r"\blabel", s4), "step 4 still files under a project-side label"


def test_start_reads_no_harness_issues_and_proposes_no_harness_review():
    assert not re.search(r"labell?ed `harness`|--label harness|\bharness review\b", START, re.I), \
        "/harness:start still reads `harness` issues or proposes a harness review"


def test_setup_asks_the_observation_question():
    s1 = SETUP.split("## 1.", 1)[1].split("## 2.", 1)[0]
    assert with_all(s1, r"\bobservations?\b", r"\bkit's repository\b", r"\bCLAUDE\.md\b"), \
        "setup's one round of questions does not ask about observations and record the answer in CLAUDE.md"


# Decision 5: a short report, status first
def test_wrap_ends_with_a_report_whose_first_line_is_the_status():
    assert with_all(WRAP, r"\breport\b", r"\bfirst\b", r"\bstatus\b"), \
        "/harness:wrap does not end with a report whose first line is the status"


# Decision 6: "done" is the check that ran
def test_no_command_requires_the_whole_suite():
    for name, text in (("/harness:task", TASK), ("/harness:build", BUILD)):
        required = with_all(text, r"\bsuite\b", r"\bpass")
        assert not required, f"{name} still requires a suite to pass: {required}"
    full = with_all(FLOW, r"\bfull suite\b", r"\bCI\b", r"\bowner asks\b")
    assert full, "the flow text does not run the full suite in CI, and locally only when the owner asks"


# Decision 7: one source
def test_claude_md_wins_where_it_says_otherwise():
    assert with_all(FLOW, r"\bCLAUDE\.md\b", r"\botherwise\b", r"\bwins?\b|\boverrides?\b|\bprecedence\b"), \
        "the flow text does not let the project's CLAUDE.md win where it says otherwise"
    assert with_all(WRAP, r"\bCLAUDE\.md\b", r"\botherwise\b", r"\bwins?\b"), \
        "/harness:wrap does not defer to the project's CLAUDE.md"


def test_a_fact_lives_in_one_file():
    for name, text in (("the flow text", FLOW), ("/harness:wrap", WRAP)):
        assert with_all(text, r"\bfact\b", r"\bone file\b"), f"{name} does not keep a fact in one file"

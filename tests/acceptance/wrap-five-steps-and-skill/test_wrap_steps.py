"""#7, criterion 1: `/harness:wrap` runs in five steps —
(1) unrecorded in time: a decision past the ADR threshold → an ADR, deferred work → an issue, a term
    → the glossary;
(2) a transition-narrative grep over changed markdown, skipping ADRs, CHANGELOG and `docs/research/`;
(3) closures after confirmation, with no ticket files under `specs/<slug>/`;
(4) observations, silent unless the owner corrected the agent or it repeated itself: search the open
    `harness` issues and comment on a match, create the label on first use, all after confirmation;
(5) commit.
*Evidence* is gone.

The steps are read in order, by position: the ticket numbers them. The ADR threshold is the flow
text's (#2, user story 16): a decision that is hard to reverse, surprising without its context and
the result of a real trade-off; the step may name it as the threshold or spell out the three.

These read the command's text: it is what the model reads when `/harness:wrap` is typed."""
import re

from wrapskill import WRAP, body, flat, label, missing, steps


def wrap_steps() -> list[str]:
    return steps(body(WRAP))


def step(n: int) -> str:
    s = wrap_steps()
    assert len(s) >= n, f"/harness:wrap has {len(s)} steps, so no step {n}: {[label(x) for x in s]}"
    return s[n - 1]


def test_wrap_runs_in_five_steps():
    s = wrap_steps()
    assert len(s) == 5, f"/harness:wrap has {len(s)} steps, not five: {[label(x) for x in s]}"


def past_the_threshold(t: str) -> bool:
    return bool(re.search(r"\bthreshold\b", t, re.I)) or all(
        re.search(p, t, re.I) for p in (r"hard to reverse", r"\bsurpris", r"trade-?offs?\b"))


def test_step_1_records_what_was_not_recorded_in_time():
    s = step(1)
    gaps = missing(s, {
        "what was not recorded when it happened":
            r"\bunrecorded\b|\bnot (?:yet )?(?:recorded|written|filed)\b|\b(?:was|were)n'?t (?:recorded|written|filed)\b"
            r"|\b(?:was|were) not (?:recorded|written|filed)\b|\bmissed\b|\bin time\b",
        "an ADR": r"\bADRs?\b",
        "only for a decision past the threshold": past_the_threshold,
        "deferred work": r"\bdefer",
        "as an issue": r"\bissues?\b",
        "a term": r"\bterms?\b",
        "to the glossary": r"glossary",
    })
    assert not gaps, f"step 1 of /harness:wrap ({label(s)}) lacks: {gaps}\n  {s}"


def test_step_2_greps_changed_markdown_for_transition_narrative_skipping_the_records():
    s = step(2)
    gaps = missing(s, {
        "a grep": r"\bgrep\b|\brg\b|\bsearch|\bscan",
        "for transition narrative": r"\btransition|\bnarrative\b",
        "over changed files": r"\bchang(?:ed|es)\b|\btouched\b|\bmodified\b|\bedited\b|\bthe diff\b",
        "of markdown": r"\bmarkdown\b|\.md\b",
        "skipping": r"\bskip|\bexcept\b|\bexclud|\bother than\b|\bleav(?:e|ing) out\b|\bnot (?:in|under)\b|\boutside\b",
        "ADRs": r"\bADRs?\b|docs/adr",
        "CHANGELOG": r"CHANGELOG",
        "docs/research/": r"docs/research",
    })
    assert not gaps, f"step 2 of /harness:wrap ({label(s)}) lacks: {gaps}\n  {s}"


def test_step_3_proposes_closures_and_acts_after_confirmation():
    s = step(3)
    gaps = missing(s, {"closures": r"\bclos(?:e|es|ed|ing|ures?)\b", "confirmation": r"\bconfirm"})
    assert not gaps, f"step 3 of /harness:wrap ({label(s)}) lacks: {gaps}\n  {s}"


def test_wrap_names_no_ticket_files_under_specs():
    hits = re.findall(r"[^.;]*(?<![\w-])specs/[^.;]*", flat(WRAP.read_text()))
    assert not hits, f"/harness:wrap still names files under specs/: {hits}"


def test_step_4_files_observations_only_when_the_owner_corrected_or_the_agent_repeated_itself():
    s = step(4)
    gaps = missing(s, {
        "observations": r"\bobserv",
        "silent otherwise": r"\bsilent\b|\bsay nothing\b|\bnothing to (?:say|report|file)\b|\bskip (?:it|this|the step)\b",
        "unless": r"\bunless\b|\bonly (?:if|when)\b|\bexcept when\b",
        "the owner corrected the agent": r"\bcorrect",
        "the agent repeated itself": r"\brepeat",
        "searches first": r"\bsearch|\blook (?:for|through)\b|\bfind\b|\blist\b",
        "the open `harness` issues": lambda t: all(re.search(p, t, re.I) for p in (r"\bopen\b", r"\bharness\b", r"\bissues?\b")),
        "comments on a match":
            lambda t: bool(re.search(r"\bcomment", t, re.I)) and bool(re.search(r"\bmatch|\bsame\b|\bexisting\b|\balready\b", t, re.I)),
        "creates the label on first use":
            lambda t: all(re.search(p, t, re.I) for p in (r"\blabel\b", r"\bcreat"))
            and bool(re.search(r"\bfirst\b|\bnot (?:yet )?exist|n't exist|\bmissing\b|\babsent\b", t, re.I)),
        "after confirmation": r"\bconfirm",
    })
    assert not gaps, f"step 4 of /harness:wrap ({label(s)}) lacks: {gaps}\n  {s}"


def test_step_5_commits():
    s = step(5)
    assert re.search(r"\bcommit", s, re.I), f"step 5 of /harness:wrap ({label(s)}) is not the commit:\n  {s}"


def test_evidence_is_gone():
    text = flat(WRAP.read_text())  # the description included: it is what the `/` menu shows
    said = re.findall(r"[^.;]*\bevidence\b[^.;]*", text, re.I)
    assert not said, f"/harness:wrap still has Evidence: {said}"
    rerun = re.findall(r"[^.;]*\bcheck command\b[^.;]*", text, re.I)
    assert not rerun, f"/harness:wrap still shows or re-runs the project's check command: {rerun}"

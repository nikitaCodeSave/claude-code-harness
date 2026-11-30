"""#11, *Where specs live* and *Names, retired routes and the suite*.

- No shipped text names `specs/` as a place a spec is written, read or closed. #10 (user story 25)
  wants "a grep for `specs/` [to find] only history", and drops backward compatibility for `specs/`
  files (Out of Scope), so shipped text names `specs/` nowhere.
- No shipped text names `/implement`, `/implement-spec`, `/retro` or `/ask-matt`; Pocock skills go
  by their short names, and `/mattpocock-skills:code-review` keeps its full name. The permission
  rule `Skill(mattpocock-skills:tdd)` is a rule, not a name a session types: the setup skill gives
  it in that form (#4) and the deny needs it.
- `/harness:task` writes the spec to the tracker the `## Agent skills` block names, and with no block
  proposes `/setup-matt-pocock-skills` before writing it; the rest of its prompt is kept.
- The flow text recommends GitHub issues, keeps `.scratch/` for a project with no remote that should
  not get one, and still says no other place holds specs or tickets.
- `/harness:start` reads open specs and tickets only in the tracker; with no block it proposes
  `/setup-matt-pocock-skills` and names GitHub issues as recommended.
- The setup skill's mattpocock-skills section recommends GitHub issues, offers `.scratch/` as the
  alternative and keeps the private `gh repo create` offer made only with the operator's consent.
- `/harness:wrap` closes a finished spec in the tracker and has no step that removes a spec file.

What #11 keeps — the rest of `/harness:task`'s prompt, the flow text's "no other place", the
`gh repo create` offer, `/harness:wrap` closing in the tracker, the retired names staying out and
`/mattpocock-skills:code-review` — is already true at the commit these tests were written on. It has
no test of its own: each is asserted first in the test of the criterion it belongs to, so a rewrite
that drops it fails, while the test still fails now on what #11 changes.

The routes #6 retired staying out of `/harness:start` is
`start-holds-routes/test_start_routes.py::test_the_retired_routes_are_gone`, unchanged."""
import re

from kittexts import (ACCEPTANCE_CRITERIA, AGENT_SKILLS, FLOW, GITHUB_ISSUES, NEGATION, NO_REMOTE, RECOMMENDED,
                      SETUP, SHOULD_NOT_GET_ONE, SPEC_FILE, SPECS_DIR, START, TASK, TRACKER, WRAP, all_sentences,
                      blocks, body, cmd, flat, rel, section, sentences, short, shipped, with_all)

RETIRED = r"(?<![\w.-])/(?:mattpocock-skills:)?(?:implement(?:-spec)?|retro|ask-matt)(?![\w-])"
# a Pocock skill by its full name, other than code-review; `Skill(mattpocock-skills:tdd)` is a permission rule
FULL_NAME = r"(?<![\w(-])/?mattpocock-skills:(?!code-review(?![\w-]))[\w-]+"
POCOCK_REVIEW = cmd("/mattpocock-skills:code-review")


# --- shipped text as a whole --------------------------------------------------------------------

def test_shipped_text_names_no_specs_folder_no_retired_command_and_no_full_pocock_name():
    # kept: the review keeps its full name where it is chosen (the flow text and /harness:start)
    lost = [rel(p) for p in (FLOW, START) if not re.search(POCOCK_REVIEW, p.read_text())]
    assert not lost, f"`/mattpocock-skills:code-review` no longer keeps its full name in {lost}"

    hits = []
    for path in shipped():
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            for what, pattern in (("specs/", SPECS_DIR), ("a retired command", RETIRED),
                                  ("a Pocock skill by its full name", FULL_NAME)):
                for m in re.finditer(pattern, line):
                    hits.append(f"{rel(path)}:{n}: {what} ({m.group(0)!r}): {short(line.strip(), 140)}")
    assert not hits, f"{len(hits)} hit(s) in shipped text:\n  " + "\n  ".join(hits)


# --- /harness:task --------------------------------------------------------------------------------

def task_kept() -> dict:
    """The rest of /harness:task's prompt, as #11 lists it."""
    b = blocks(body(TASK))
    whole = flat(TASK.read_text())  # the description included: it is part of what the prompt says
    return {
        "the interview runs until the spec could be written":
            [s for s in all_sentences(body(TASK))
             if re.search(r"\binterview", s, re.I) and re.search(r"\buntil\b", s, re.I)
             and re.search(r"\b(?:could|can)\b[^.]*\b(?:writ|spec)", s, re.I)],
        "the spec states what and why, acceptance criteria as checkable statements, and non-goals":
            with_all(b, r"\bwhat and why\b", ACCEPTANCE_CRITERIA, r"\bcheckable\b", r"\bnon-goals?\b"),
        "a fixed interface is copied verbatim": with_all(b, r"\binterface", r"\bverbatim\b", r"\bfix"),
        "the build happens in the same session":
            with_all(b, r"\bbuild\b") and with_all([whole], r"\bbuild\b[^.;]{0,40}\b(?:same|this) session\b"
                                                   r"|\b(?:same|this) session\b[^.;]{0,40}\bbuild")
            and not with_all(sentences(whole), r"\bbuild", r"\b(?:fresh|new|separate|own|another) session\b"),
        "done is reported with the command and its output":
            with_all(b, r"\bdone\b", r"\breport", r"\bcommand\b", r"\boutput\b"),
        "nothing the conversation already settled is asked again":
            with_all(all_sentences(body(TASK)), r"\balready\b|\bsettled\b",
                     r"\bask\w*\b[^.;]*\bagain\b|\b(?:don't|do not|never) ask\b|\bask only\b"),
    }


def test_task_writes_the_spec_to_the_tracker_the_agent_skills_block_names():
    dropped = [k for k, v in task_kept().items() if not v]
    assert not dropped, f"/harness:task's prompt lost what #11 keeps: {dropped}"

    to_tracker = with_all(blocks(body(TASK)), r"\bspec\b", TRACKER, AGENT_SKILLS, r"\bwrit")
    assert to_tracker, ("/harness:task does not write the spec to the tracker the `## Agent skills` block names:\n  "
                        + flat(body(TASK)))
    elsewhere = with_all(all_sentences(body(TASK)), r"\bspecs?\b",
                         r"\b(?:another|other|different) (?:place|location|path|file)\b|\belsewhere\b"
                         r"|\bsomewhere else\b|" + SPECS_DIR)
    assert not elsewhere, f"/harness:task still offers a place for the spec other than the tracker: {elsewhere}"


def test_task_without_the_block_proposes_setup_before_writing_the_spec():
    hits = [s for s in with_all(blocks(body(TASK)), cmd("/setup-matt-pocock-skills"), AGENT_SKILLS + "|" + TRACKER,
                                NEGATION)
            if re.search(r"\bbefore\b[^.;]{0,60}\b(?:writ|spec)|\bfirst\b", s, re.I)]
    assert hits, ("/harness:task does not propose `/setup-matt-pocock-skills` before writing the spec when "
                  "there is no `## Agent skills` block:\n  " + flat(body(TASK)))


# --- the flow text --------------------------------------------------------------------------------

def test_flow_text_recommends_github_issues_and_keeps_scratch_for_a_project_with_no_remote():
    text = FLOW.read_text()
    # kept: no other place holds specs or tickets
    only = with_all(blocks(text), r"\bspecs?\b", r"\btickets?\b",
                    r"\bno other place\b|\bnowhere else\b|\bnothing else (?:holds|keeps)\b|\bonly (?:in )?(?:the|that) tracker\b")
    assert only, "the flow text no longer says no other place holds specs or tickets"

    recommended = with_all(all_sentences(text), GITHUB_ISSUES, RECOMMENDED)
    assert recommended, "the flow text does not name GitHub issues as the recommended tracker"
    scratch = with_all(all_sentences(text), r"\.scratch/", NO_REMOTE, SHOULD_NOT_GET_ONE)
    assert scratch, ("the flow text does not keep `.scratch/` for a project with no remote that should not get one: "
                     f"{with_all(all_sentences(text), r'[.]scratch/')}")


# --- /harness:start -------------------------------------------------------------------------------

def test_start_reads_open_specs_and_tickets_only_in_the_tracker():
    bs = blocks(body(START))
    # kept: open specs and tickets are read in the tracker
    in_tracker = with_all(bs, r"\bopen\b", r"\bspecs?\b", r"\btickets?\b", TRACKER)
    assert in_tracker, "/harness:start no longer reads open specs and tickets in the tracker"

    other = [s for b in bs for s in sentences(b) if re.search(SPEC_FILE, s, re.I)]
    assert not other, f"/harness:start still reads specs somewhere other than the tracker: {other}"


def test_start_without_the_block_proposes_setup_and_names_github_issues_as_recommended():
    hits = [b for b in with_all(blocks(body(START)), cmd("/setup-matt-pocock-skills"), AGENT_SKILLS, NEGATION)
            if with_all(sentences(b), GITHUB_ISSUES, RECOMMENDED)]
    assert hits, ("/harness:start does not propose `/setup-matt-pocock-skills` with GitHub issues named as "
                  "recommended when there is no `## Agent skills` block: "
                  f"{with_all(blocks(body(START)), cmd('/setup-matt-pocock-skills'))}")


# --- the setup skill ------------------------------------------------------------------------------

def test_setup_recommends_github_issues_offers_scratch_and_keeps_the_private_repo_offer():
    s = section(SETUP.read_text(), r"mattpocock-skills")
    assert s, "the setup skill has no mattpocock-skills section"
    # kept: a private `gh repo create`, offered and run only with the operator's consent
    offer = with_all(blocks(s), r"gh repo create", r"--private",
                     r"\bconsent\b|\bonly (?:with|after|once|if)\b|\bconfirm|\bagrees?\b|\bpermission\b")
    assert offer, "the mattpocock-skills section lost the private `gh repo create` offer made only with consent"

    recommended = with_all(all_sentences(s), GITHUB_ISSUES, RECOMMENDED)
    assert recommended, "the mattpocock-skills section does not name GitHub issues as the recommended tracker"
    alternative = with_all(all_sentences(s), r"\.scratch/",
                           r"\balternative\b|\botherwise\b|\binstead\b|\bfallback\b|" + NO_REMOTE + "|" + SHOULD_NOT_GET_ONE)
    assert alternative, ("the mattpocock-skills section does not name `.scratch/` as the alternative: "
                         f"{with_all(all_sentences(s), r'[.]scratch/')}")


# --- /harness:wrap --------------------------------------------------------------------------------

def test_wrap_closes_a_finished_spec_in_the_tracker_and_removes_no_spec_file():
    text = body(WRAP)
    # kept: a finished spec is closed in the tracker
    closed = with_all(all_sentences(text), r"\bspecs?\b", r"\bclos", TRACKER)
    assert closed, "/harness:wrap no longer closes a finished spec in the tracker"

    removes = [s for s in all_sentences(text)
               if re.search(SPEC_FILE, s, re.I) and re.search(r"\bremov|\bdelet|\bgit rm\b|\brm\b|\bgoes\b", s, re.I)]
    assert not removes, f"/harness:wrap still has a step that removes a spec file: {removes}"

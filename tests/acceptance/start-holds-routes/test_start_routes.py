"""#6, criterion 1: routes follow the map and on-ramps in #2; the `/grill-me`, `/retro`,
`/to-questionnaire`, `/wait-what`, `/triage`, `/handoff` routes and the reference list are gone;
`/research` and `/improve-codebase-architecture` are present.

The map, from #2 (Implementation Decisions → Commands → start; user story 19): two forks — does it
resolve in conversation, does it fit one session. Fits one session → `/harness:task` → review →
`/harness:wrap`; does not fit → `/to-spec` → `/to-tickets` → per ticket `/harness:tests` in its own
session, then `/harness:build` in a fresh one; large and foggy → `/wayfinder`, merging at
`/to-spec`. On-ramps: idea → `/grill-with-docs`, bug → `/harness:bugfix`, research → `/research` →
file → grilling, code health → `/improve-codebase-architecture`, resume → `/harness:start`.

#59 retired the `/triage` part of "are gone": a failure report or a pile of issues to sort goes to
`/triage` (#58, decision 6.1), so that name is not in `GONE` and its check is deleted.

These read the command's text: it is what the model reads when `/harness:start` is typed."""
import re

import pytest

from routes import START, blocks, body, cmd, in_order, with_all

REVIEW = r"review|/code-review|/harness:check"


def start_blocks() -> list[str]:
    return blocks(body(START))


# --- the map ----------------------------------------------------------------------------------

def fork_conversation(bs):
    return [b for b in bs if re.search(r"(?:resolv|answer)\w*[^.;]{0,60}\bconversation\b"
                                       r"|\bconversation\b[^.;]{0,60}(?:resolv|answer)\w*", b, re.I)]


def fits_one_session(bs):
    return [b for b in with_all(bs, r"\bone session\b")
            if in_order(b, cmd("/harness:task"), REVIEW, cmd("/harness:wrap"))]


def does_not_fit(bs):
    return [b for b in with_all(bs, r"\bfresh\b", r"\bown session\b|\bseparate session\b|\bits own\b")
            if in_order(b, cmd("/to-spec"), cmd("/to-tickets"), cmd("/harness:tests"), cmd("/harness:build"))]


def large_and_foggy(bs):
    return with_all(bs, cmd("/wayfinder"), cmd("/to-spec"), r"\blarge\b|\bfogg?y\b|\bunclear\b",
                    r"\bmerg|\bjoin|\bconverg|\bback (?:in)?to\b|\bfeeds? into\b|\blands? (?:at|in)\b")


MAP = {
    "fork: does it resolve in conversation": fork_conversation,
    "fits one session → /harness:task → review → /harness:wrap": fits_one_session,
    "does not fit → /to-spec → /to-tickets → per ticket /harness:tests in its own session, "
    "then /harness:build in a fresh one": does_not_fit,
    "large and foggy → /wayfinder, merging at /to-spec": large_and_foggy,
}


@pytest.mark.parametrize("leg", list(MAP))
def test_the_map_of_2(leg):
    assert MAP[leg](start_blocks()), f"{START.name} of /harness:start has no route for the map's leg: {leg}"


# --- the on-ramps -----------------------------------------------------------------------------

def without_commands(b: str) -> str:
    return re.sub(r"/[\w:-]+", " ", b)


ON_RAMPS = {
    "idea → /grill-with-docs":
        lambda bs: [b for b in with_all(bs, cmd("/grill-with-docs")) if re.search(r"\bidea", without_commands(b), re.I)],
    "bug → /harness:bugfix":
        lambda bs: [b for b in with_all(bs, cmd("/harness:bugfix")) if re.search(r"\bbug", without_commands(b), re.I)],
    "research → /research → file → grilling":
        lambda bs: [b for b in bs if in_order(b, cmd("/research"), r"\bfile\b|\.md\b|docs/research", r"\bgrill")],
    "code health → /improve-codebase-architecture":
        lambda bs: [b for b in with_all(bs, cmd("/improve-codebase-architecture"))
                    if re.search(r"\bhealth|\bquality|\brefactor|\bdebt\b|\btid(?:y|ied)\b", without_commands(b), re.I)],
    "resume → /harness:start":
        lambda bs: with_all(bs, r"\bresum", cmd("/harness:start") + r"|\bthis command\b"),
}


def test_the_on_ramps_of_2():
    bs = start_blocks()
    missing = [name for name, find in ON_RAMPS.items() if not find(bs)]
    assert not missing, f"/harness:start lacks the on-ramps of #2: {missing}"


def test_research_and_improve_codebase_architecture_are_present():
    text = body(START)
    missing = [n for n in ("/research", "/improve-codebase-architecture") if not re.search(cmd(n), text)]
    assert not missing, f"/harness:start does not name {missing}"


# --- what is gone -----------------------------------------------------------------------------

GONE = ["/grill-me", "/retro", "/to-questionnaire", "/wait-what", "/handoff"]


def test_the_retired_routes_are_gone():
    text = body(START)
    left = [n for n in GONE if re.search(cmd(n), text)]
    assert not left, f"/harness:start still routes to {left}"


def test_the_reference_list_is_gone():
    text = body(START)
    found = []
    if re.search(r"\bfor reference\b", text, re.I):
        found.append("a 'for reference' list")
    # an entry of the list: a line that opens with a command and then describes it
    found += [ln.strip() for ln in text.splitlines()
              if re.match(r"^\s*[-*+]\s+`/[\w:-]+[^`]*`\s*(?:—|–|-|:)\s+\w", ln)]
    found += [ln.strip() for ln in text.splitlines() if re.search(r"^\s*[-*+]?\s*From mattpocock-skills\b", ln, re.I)]
    assert not found, "/harness:start still carries the reference list:\n" + "\n".join(found)

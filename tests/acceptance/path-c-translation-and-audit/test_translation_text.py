"""#5, criteria 1 and 2: path C's **translation** in the setup skill's text (§3).

Criterion 1: translation removes the copied kit block and rule sets that retell the flow; keeps
project skills, rules, checks, *Commands*, *Boundaries* and `## Agent skills`; keeps the main file
(an `AGENTS.md`-first project stays so, `CLAUDE.md` stays a bridge); returns translated headings to
English anchors.

Criterion 2: translation acts only after the owner approves the list; removing an actively used
skill needs its own confirmation.

The skill's text is what the model doing the translation reads, so these read it; what a translation
actually leaves behind is checked on a session in `test_c_session_evals.py`. "The copied kit block"
is the glossary's **old kit block** (its `_Avoid_` names "copied kit block"), so either that term or
its two headings counts as naming it."""
import re

from pathc import clauses, part, units, with_all

REMOVE = r"remov|delet|drop|\bcut\b|strip|\bgoes\b|\bgo\b|take[sn]? out"
KEEP = r"\bkeep|\bkept\b|\bstay|\bleave|\bleft\b|untouched|preserv|never remov|not remov"


def translation() -> str:
    return part("translation")


# --- criterion 1 ------------------------------------------------------------------------------

def test_translation_removes_the_old_kit_block():
    t = translation()
    named = [u for u in units(t) if re.search(r"old kit block", u, re.I)
             or (re.search(r"How we work", u) and re.search(r"Project knowledge", u))]
    assert named, "the translation part does not name the old kit block (or its two headings)"
    assert with_all(named, REMOVE), f"the translation part names the old kit block but does not remove it: {named}"


def test_translation_removes_rule_sets_that_retell_the_flow():
    hits = with_all(clauses(translation()), r"rule ?sets?|rulebooks?", r"\bflow\b")
    assert hits, "the translation part does not remove the rule sets that retell the flow"
    assert with_all(hits, REMOVE + r"|replace"), f"rule sets are named but not removed: {hits}"


KEPT = {
    "project skills": r"(?<!Agent )\bskills\b",
    "rules": r"\brules\b",
    "checks": r"\bchecks\b",
    "*Commands*": r"(?-i:Commands)",
    "*Boundaries*": r"(?-i:Boundaries)",
    "`## Agent skills`": r"(?-i:Agent skills)",
}


def test_translation_keeps_the_project_harness():
    t = translation()
    assert re.search(KEEP, t, re.I), "the translation part says nothing about what it keeps"
    missing = [name for name, pat in KEPT.items() if not re.search(pat, t, re.I)]
    assert not missing, f"the translation part does not say it keeps: {missing}"


def test_translation_keeps_the_main_file():
    t = translation()
    agents = with_all(units(t), r"AGENTS\.md", KEEP)
    assert agents, "the translation part does not say an AGENTS.md-first project stays so"
    bridge = [u for u in units(t) if re.search(r"\bbridge\b|@AGENTS\.md", u)]
    assert bridge, "the translation part does not say CLAUDE.md stays a bridge to AGENTS.md"


def test_translation_returns_translated_headings_to_english_anchors():
    hits = with_all(units(translation()), r"\bheadings?\b", r"\bEnglish\b")
    assert hits, "the translation part does not return translated headings to English anchors"


# --- criterion 2 ------------------------------------------------------------------------------

def test_translation_acts_only_after_the_owner_approves_the_list():
    hits = with_all(units(translation()), r"\bowner\b|\boperator\b", r"approv|confirm", r"\blist")
    assert hits, "the translation part does not wait for the owner to approve the list before acting"


def test_removing_an_actively_used_skill_needs_its_own_confirmation():
    used = with_all(clauses(translation()), r"\bskill\b", r"actively used|in use|still used|used actively",
                    r"confirm")
    assert used, "the translation part does not ask for confirmation before removing an actively used skill"
    own = [c for c in used if re.search(r"\bown\b|separate|individual|apart from|beyond|in addition|on top of"
                                        r"|even (?:if|when|after|on|though)|\bagain\b|second|another|by name", c, re.I)]
    assert own, f"the confirmation for an actively used skill is not its own, apart from the list's: {used}"

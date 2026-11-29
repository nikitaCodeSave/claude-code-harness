"""#7, criterion 2: `trajectory` is removed; `/harness:skill <what>` writes a project skill or
shortens an existing one from this session's trajectory in one pass; the trigger is an operation
needed a second time; the list of third-party helpers moves to the manual.

From #2: "one pass, no loop" (Implementation Decisions → Commands → skill) — the retired
`/harness:trajectory` re-edited a skill "again, until the run takes the shortest chain"; and the
project harness grows "on repetition, not on one long search" (user story 27), so a task "finally
solved" after a long search is no longer the trigger. The helpers are the four the command names at
this commit: `skill-conductor`, `developing-ai-agents`, `writing-for-agents`, `skill-creator`.

These read the command's text, frontmatter included: the description is what the `/` menu shows."""
import re

from wrapskill import MANUALS, PLUGIN, REPO, SKILL, body, flat, missing, split_frontmatter

HELPERS = ("skill-conductor", "developing-ai-agents", "writing-for-agents", "skill-creator")


def test_trajectory_is_removed():
    d = PLUGIN / "skills" / "trajectory"
    assert not d.exists(), f"{d.relative_to(REPO)} still ships"
    named = [str(p.relative_to(REPO)) for p in PLUGIN.rglob("SKILL.md")
             if re.search(r"(?m)^name:\s*['\"]?trajectory['\"]?\s*$", split_frontmatter(p.read_text())[0])]
    assert not named, f"a skill named trajectory still ships: {named}"


def test_skill_writes_a_project_skill_or_shortens_an_existing_one():
    b = flat(body(SKILL))
    gaps = missing(b, {
        "writes a project skill": lambda t: ".claude/skills/" in t and bool(re.search(r"\bwrit|\bcreat", t, re.I)),
        "or shortens an existing one":
            lambda t: bool(re.search(r"\bexist|\balready\b", t, re.I))
            and bool(re.search(r"\bshort(?:en|er)\b|\btighten|\btrim|\bcut\b", t, re.I)),
    })
    assert not gaps, f"/harness:skill lacks: {gaps}\n  {b}"


def test_skill_works_from_this_sessions_trajectory():
    b = flat(body(SKILL))
    # the word, not the retired command's name
    gaps = missing(b, {"the trajectory": r"(?<![\w:/-])trajector|\btool calls?\b", "of this session": r"\bthis session\b"})
    assert not gaps, f"/harness:skill does not work from this session's trajectory; it lacks: {gaps}\n  {b}"


def test_skill_takes_one_pass_with_no_loop():
    b = flat(body(SKILL))
    assert re.search(r"\bone pass\b|\bsingle pass\b|\bin one go\b|\bone round\b", b, re.I), \
        f"/harness:skill does not say it takes one pass:\n  {b}"
    loop = re.findall(r"[^.;]*(?:\buntil\b[^.;]*\b(?:run|chain|shortest)\b|\bfresh session\b[^.;]*/harness:)[^.;]*", b, re.I)
    assert not loop, f"/harness:skill still loops: {loop}"


def test_the_trigger_is_an_operation_needed_a_second_time():
    t = flat(SKILL.read_text())
    assert re.search(r"\bsecond time\b|\btwice\b|\bmore than once\b|\bneeded again\b|\brepeat(?:s|ed|ing)?\b", t, re.I), \
        f"/harness:skill does not name an operation needed a second time as its trigger:\n  {t}"
    stale = re.findall(r"[^.;]*(?:\bfinally solved\b|\blong search\b)[^.;]*", t, re.I)
    assert not stale, f"/harness:skill still triggers on a task finally solved after a long search: {stale}"


def test_the_helper_list_lives_in_the_manual_not_in_the_command():
    for m in MANUALS:
        absent = [h for h in HELPERS if h not in m.read_text()]
        assert not absent, f"{m.relative_to(REPO)} does not list the helpers {absent}"
    named = [h for h in HELPERS if h in SKILL.read_text()]
    assert not named, f"/harness:skill still lists third-party helpers: {named}"

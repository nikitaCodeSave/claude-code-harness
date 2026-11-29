"""#4, criterion 1: the root template has *Purpose*, *Commands* (whole repo, a single test,
CI-only checks), *Boundaries* with *Ask first* defaults (a new CI job, a new class of slow tests);
no *How we work*, no *Project knowledge*; the budget is recalculated (#2: "a template of about 25
lines", "the line budget is recalculated for a file without the flow")."""
import re

from setupshape import (MARKER, OLD_SECTIONS, ROOT_TEMPLATE, flat, h2, h2_section, items, make_repo, root_budget,
                        run_hook, supplied, with_marker)


def template() -> str:
    return ROOT_TEMPLATE.read_text()


def test_sections_are_purpose_commands_and_boundaries_without_the_flow():
    t = template()
    stale = [h for h in h2(t) if OLD_SECTIONS.search(h)]
    assert not stale, f"the root template still carries the flow's sections: {stale}"
    # already true at the commit these tests were written on; kept so the rewrite keeps them
    assert {"Commands", "Boundaries"} <= set(h2(t)), f"headings: {h2(t)}"
    before = t.split("## Commands", 1)[0].splitlines()[1:]
    purpose = [line for line in before if line.strip() and line.strip() != MARKER]
    assert purpose, "no *Purpose* between the title and ## Commands"
    commands = flat(h2_section(t, r"^Commands") or "")
    for what, pat in (("the whole repo", r"whole[- ]repo"), ("a single test", r"single[- ]test"),
                      ("CI-only checks", r"CI[- ]only")):
        assert re.search(pat, commands, re.I), f"*Commands* does not name {what}: {commands!r}"


def test_ask_first_defaults_name_a_new_ci_job_and_a_new_class_of_slow_tests():
    boundaries = h2_section(template(), r"^Boundaries") or ""
    ask = [i for i in items(boundaries) if re.search(r"ask first", i, re.I)]
    assert ask, f"*Boundaries* has no *Ask first* line: {boundaries!r}"
    assert re.search(r"\bCI jobs?\b", ask[0], re.I), f"*Ask first* does not name a new CI job: {ask[0]!r}"
    assert re.search(r"\bslow tests?\b", ask[0], re.I), f"*Ask first* does not name slow tests: {ask[0]!r}"


def test_template_is_about_25_lines():
    n = len(template().splitlines())
    assert n <= 30, f"the root template is {n} lines; #2 sets about 25"


def test_setup_states_a_budget_recalculated_without_the_flow():
    budget = root_budget()
    assert budget < 120, f"the §2 root budget ({budget}) is still the one for a file carrying the flow"
    n = len(template().splitlines())
    assert n <= budget, f"the template ({n} lines) does not fit the budget §2 states ({budget})"


def test_a_project_set_up_from_the_template_receives_the_flow(tmp_path):
    """The hook stays silent while a project's CLAUDE.md carries the old kit block, so a template
    that still had it would leave every newly set-up project without the flow."""
    repo = make_repo(tmp_path / "project", {"CLAUDE.md": with_marker(template()), "README.md": "project\n"})
    proc = run_hook(repo)
    assert supplied(proc), (f"the hook supplied nothing to a project whose CLAUDE.md is the template "
                            f"(exit {proc.returncode}, stdout {proc.stdout[:200]!r})")

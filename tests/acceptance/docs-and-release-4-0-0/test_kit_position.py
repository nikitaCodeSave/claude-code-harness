"""#9, criteria 2 and 3, and the owner's comment on `.claude/CLAUDE.md`:
- this repo's `AGENTS.md` states the kit's position as one setup skill, user-invoked commands,
  templates and one `SessionStart` hook;
- `.claude/CLAUDE.md`, section *Инвариант* ("один setup-скилл и три шаблона, плюс пользовательские
  команды flow"), needs the same update;
- the `plugin.json` description matches. The marketplace entry repeats that description word for
  word, so it is held to the same: a copy left saying "no agents or hooks" is the contradiction
  `AGENTS.md` warns about ("an edit that fixes one copy leaves the others asserting the opposite").

The position is the sentence that says "position" in `AGENTS.md`; in `.claude/CLAUDE.md` it is the
*Инвариант* section."""
import re

from docs400 import AGENTS, DEV_CLAUDE, NO_HOOKS, marketplace_entry, plugin_description, section, sentences, units

ONE_HOOK_EN = r"\bone\s+`?SessionStart`?\s+hook\b"
POSITION_EN = {
    "one setup skill": r"\bone\s+setup skill\b",
    "user-invoked commands": r"\buser-invoked commands\b",
    "templates": r"\btemplates\b",
    "one SessionStart hook": ONE_HOOK_EN,
}
POSITION_RU = {
    "один setup-скилл": r"\bодин\s+setup-скилл",
    "команды": r"\bкоманд",
    "шаблоны": r"\bшаблон",
    "один SessionStart-хук": r"\bодин\s+(?:`?SessionStart`?[\s-]*хук|хук\w*\s+`?SessionStart`?)",
}


def missing(text, need):
    return [name for name, pat in need.items() if not re.search(pat, text, re.I)]


def test_agents_md_states_the_position_with_one_sessionstart_hook():
    stated = [s for u in units(AGENTS.read_text()) for s in sentences(u) if re.search(r"\bposition\b", s)]
    assert stated, "AGENTS.md has no sentence stating the kit's position"
    best = min(stated, key=lambda s: len(missing(s, POSITION_EN)))
    gaps = missing(best, POSITION_EN)
    assert not gaps, f"AGENTS.md states the kit's position without {gaps}:\n  {best}"


def test_dev_claude_md_invariant_names_the_hook():
    inv = section(DEV_CLAUDE.read_text(), r"Инвариант")
    assert inv is not None, ".claude/CLAUDE.md has no section Инвариант"
    gaps = missing(inv, POSITION_RU)
    assert not gaps, f".claude/CLAUDE.md, Инвариант, states the kit's position without {gaps}:\n  {' '.join(inv.split())}"


def check_description(where, desc):
    problems = []
    m = NO_HOOKS["en"].search(desc)
    if m:
        problems.append(f"says the kit ships no hooks: {m.group(0)!r}")
    gaps = missing(desc, POSITION_EN)
    if gaps:
        problems.append(f"does not name {gaps}")
    assert not problems, f"{where} " + "; ".join(problems) + f":\n  {desc}"


def test_plugin_json_description_matches_the_position():
    check_description("plugins/harness/.claude-plugin/plugin.json description", plugin_description())


def test_marketplace_entry_description_matches_the_position():
    check_description(".claude-plugin/marketplace.json, the harness entry's description",
                      marketplace_entry()["description"])

"""#9, criterion 5: CHANGELOG 4.0.0 and the README's *How we work — and why* (and the `.ru.md`
twin) record the execution gate (#8): with the flow from the hook, 7/9 runs reached full acceptance
against the `CLAUDE.md` block's 9/9. On the one task where the hook fell short, the result was 3/6
against 6/6, and the same text placed in `CLAUDE.md` scored 5/6, so a channel effect is not
established. The release went ahead on the owner's decision. The fallback, if a project observes the
flow not being followed, is a kit-owned file in `.claude/rules/`.

Each of the three places must carry each fact; numbers may be written 7/9, 7 of 9 or 7 из 9.
- the tally: one list item or paragraph names the hook with 7/9 and 9/9 (7 of 9 and 9 of 9 already
  appear in the README for other measurements, so the hook must be in the same unit);
- the task the hook fell short on: one unit with 3/6, 6/6 and 5/6 and `CLAUDE.md`;
- a sentence saying the channel effect is not established;
- a sentence saying the release went ahead on the owner's decision;
- a unit naming `.claude/rules/` as the fallback."""
import re

import pytest

from docs400 import HOOK_WORD, VERSION, changelog_entry, frac, sentences, units, why_section

NOT_ESTABLISHED = re.compile(r"not\s+(?:been\s+)?(?:established|shown|proven|demonstrated|confirmed)|unproven"
                             r"|не\s+(?:был[аио]?\s+)?(?:установлен|доказан|подтвержд|показан)", re.I)
OWNER_DECISION = re.compile(r"owner(?:'s|’s)\s+decision|owner\s+decided|decided\s+by\s+the\s+owner"
                            r"|decision\s+of\s+the\s+owner|решени\w*\s+владельц|владел\w*\s+решил", re.I)
RELEASE = re.compile(r"\breleas|релиз|выпуск|выпущен", re.I)
FALLBACK = re.compile(r"fall\s*back|запасн|резервн", re.I)

FACTS = {
    "hook 7/9 against the block's 9/9": lambda us: any(
        HOOK_WORD.search(u) and frac(7, 9).search(u) and frac(9, 9).search(u) for u in us),
    "on the task it fell short: hook 3/6, block 6/6, same text in CLAUDE.md 5/6": lambda us: any(
        frac(3, 6).search(u) and frac(6, 6).search(u) and frac(5, 6).search(u) and "CLAUDE.md" in u for u in us),
    "a channel effect is not established": lambda us: any(
        re.search(r"channel|канал", s, re.I) and NOT_ESTABLISHED.search(s) for u in us for s in sentences(u)),
    "the release went ahead on the owner's decision": lambda us: any(
        RELEASE.search(s) and OWNER_DECISION.search(s) for u in us for s in sentences(u)),
    "the fallback: a kit-owned file in .claude/rules/": lambda us: any(
        ".claude/rules/" in u and FALLBACK.search(u) for u in us),
}

PLACES = {
    f"CHANGELOG.md {VERSION}": changelog_entry,
    "README.md, How we work — and why": lambda: why_section("README.md"),
    "README.ru.md, its twin": lambda: why_section("README.ru.md"),
}


@pytest.mark.parametrize("place", PLACES)
def test_execution_gate_is_recorded(place):
    text = PLACES[place]()
    assert text is not None, f"{place}: the section is missing"
    us = units(text)
    gaps = [name for name, ok in FACTS.items() if not ok(us)]
    assert not gaps, f"{place} does not record the execution gate's: {gaps}"

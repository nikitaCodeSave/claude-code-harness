"""#9, the owner's comment on README:23, :88, :118 and manual:298, :300 (and their `.ru.md` twins):
they still describe the 3.x template. The 4.0 facts, from that comment: the root template is 25
lines with a ≤ 80 budget (aim 25–50); the contract path goes under `ask` with no ADR; `REVIEW.md` is
a caveat for teams on the managed GitHub Code Review service. README:118 (the `specs/<slug>`
fallback tracker) is criterion 6's grep and is checked there.

How each is read, across all four documents so a stale fact cannot move to another one:
- the 3.x budget is any "≤ 120", "120 lines", "over 120" or "60–90"; the root `CLAUDE.md` row of
  the README's table of what lands (a row whose first cell is `CLAUDE.md`) states ≤ 80;
- that row does not list *How we work* or *Project knowledge*: the flow no longer lands in the
  project's file;
- no list item, row or paragraph ties a change to a contract to an ADR;
- every list item, row or paragraph that names `REVIEW.md` names the Code Review service."""
import re

from docs400 import DOCS, READMES, lang, read, short, tables, units

OLD_BUDGET = {
    "en": re.compile(r"≤\s*120\b|\b120\s+lines\b|\b(?:over|more than|above)\s+120\b|\b60\s*[–-]\s*90\b", re.I),
    "ru": re.compile(r"≤\s*120\b|\b120\s+строк|(?:больше|свыше|более)\s+120\b|\b60\s*[–-]\s*90\b", re.I),
}
BUDGET_80 = re.compile(r"≤\s*80\b|\b80\s+(?:lines|строк)", re.I)
FLOW_SECTIONS = re.compile(r"How we work|Project knowledge", re.I)
CONTRACT = re.compile(r"\bcontracts?\b|контракт", re.I)
ADR = re.compile(r"\bADRs?\b")


def root_rows(doc):
    return [row for t in tables(read(doc)) for row in t if re.match(r"`CLAUDE\.md`", row[0])]


def test_no_3x_root_budget_and_the_readme_states_80():
    problems = [f"{doc}: {short(u)}" for doc in DOCS for u in units(read(doc)) if OLD_BUDGET[lang(doc)].search(u)]
    for doc in READMES:
        rows = root_rows(doc)
        if not rows:
            problems.append(f"{doc}: no table row for the root `CLAUDE.md`")
        elif not any(BUDGET_80.search(" | ".join(r)) for r in rows):
            problems.append(f"{doc}: the root `CLAUDE.md` row does not state ≤ 80: {short(' | '.join(rows[0]))}")
    assert not problems, "the docs still give the 3.x budget, not ≤ 80:\n  " + "\n  ".join(problems)


def test_root_claude_md_row_does_not_list_the_flow():
    hits = [f"{doc}: {short(' | '.join(r))}" for doc in READMES for r in root_rows(doc)
            if FLOW_SECTIONS.search(" | ".join(r[1:]))]
    assert not hits, "the README still says the root CLAUDE.md holds How we work / Project knowledge:\n  " \
        + "\n  ".join(hits)


def test_a_contract_change_needs_no_adr():
    hits = [f"{doc}: {short(u)}" for doc in DOCS for u in units(read(doc)) if CONTRACT.search(u) and ADR.search(u)]
    assert not hits, "the docs still tie a contract change to an ADR (the contract path goes under ask):\n  " \
        + "\n  ".join(hits)


def test_review_md_is_a_caveat_for_the_code_review_service():
    hits = [f"{doc}: {short(u)}" for doc in DOCS for u in units(read(doc))
            if "REVIEW.md" in u and "Code Review" not in u]
    assert not hits, "REVIEW.md is still advised without the managed Code Review service it is for:\n  " \
        + "\n  ".join(hits)

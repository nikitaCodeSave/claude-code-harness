"""#12, *README and `AGENTS.md`*.

- Every basis the manual dropped is present in the README's *How we work — and why*, in English and in
  Russian.
- The README's line describing the manual matches the manual's shape.
- `AGENTS.md` says that a "not measured" note goes in the README or the CHANGELOG, never in the manual
  or in shipped text.

*A basis* is what `AGENTS.md` names one: a measurement, a first-party source, published research, an
established practice — and the "not measured" note where there is none. `BASES` lists every basis the
manual carried at the commit these tests were written on (09cf946), each with how it reads in the
README's section; #12's manual carries none, so each must be there. Those the README section already
held at that commit (the interview's 3 and 7–9 of 9, the build's 8, 7 and 9 of 9, the ticket flow's
11×, the pipeline's 3.1–4.4×, `/tdd`'s 0.05 and 3–8.5×, the knowledge rules' 3 of 3, +17% and 8 and 18
of 19, the dropped interface line, the review that always finds something, the hook against the
block, a ticket's tests not measured on their own, the ADR threshold not measured) are left out of
`BASES`: the criterion is already true of them.

The README's line describing the manual is its line in *Repository layout*, `docs/manual.md` and what
it holds; it matches the manual's shape when it names its parts — install, every session, the routes,
the Pocock skills, between sessions, don't — and calls none of it "flow", which the manual keeps for
the flow text."""
import re

import pytest

from manual41 import AGENTS, LANGS, README, bases, blocks, missing, sentences, short, with_all

BASES = {
    "an owner who corrected the report got 5 of 9 without an interview": {
        "en": [r"\b5 of 9\b", r"\bcorrect"], "ru": [r"\b5 из 9\b", r"прав"]},
    "the re-read instruction placed in /harness:task: 0 of 3 after compaction": {
        "en": [r"\b0 of 3\b", r"\bcompact|re-read"], "ru": [r"\b0 из 3\b", r"сжат|перечит|compact"]},
    "scope limits dropped by compaction: two external studies, not verified here": {
        "en": [r"\bscope limits?\b", r"\bcompact"], "ru": [r"рамк\w*\s+задач|границ\w*\s+задач|scope", r"сжат|compact"]},
    "Claude Code's best practices: \"Use subagents to protect your context window\" is among what to stop doing": {
        "en": [r"protect your context window"], "ru": [r"protect your context window"]},
    "/compact as the last option: Pocock's ask-matt": {
        "en": [r"(?<!/)\bask-matt\b", r"/compact|\bcompact"], "ru": [r"(?<!/)\bask-matt\b", r"/compact|сжат"]},
    "who reviews by risk: Anthropic's account of how its Claude Code team reviews": {
        "en": [r"\bAnthropic\b", r"\brisk\b", r"\breview"], "ru": [r"\bAnthropic\b", r"риск", r"ревью"]},
    "the measured review ran in a separate session; /harness:check's fresh subagent for the same reason": {
        "en": [r"\breview", r"\bseparate session\b", r"\bsubagent|/harness:check"],
        "ru": [r"ревью", r"отдельн\w*\s+сесси", r"субагент|/harness:check"]},
    "a grilling before the build is not measured on its own": {
        "en": [r"\bgrill", r"\bbefore the build\b|\bon its own\b", r"\bnot (?:been )?measured\b|\bunmeasured\b"],
        "ru": [r"грил|grill", r"перед\s+сборкой|отдельно", r"не\s+измер"]},
    "the interview, review and fix prompts are the measured ones; tests and build adapt the whole-spec prompts": {
        "en": [r"\bprompts?\b", r"\badapt|\bcarr(?:y|ies) over\b", r"\bticket"],
        "ru": [r"промпт", r"перенос|адаптир", r"тикет"]},
    "the /harness:skill procedure and the skill helpers are not measured": {
        "en": [r"/harness:skill|\bproject skills?\b", r"\bnot (?:been )?measured\b|\bunmeasured\b|\bhas(?:n't| not) measured\b"],
        "ru": [r"/harness:skill|проектн\w+\s+скилл", r"не\s+измер"]},
    "months of accumulation were not modelled": {
        "en": [r"\bmonths\b", r"\bnot modell?ed\b|\bnot measured\b"], "ru": [r"месяц", r"не\s+моделир|не\s+измер"]},
    "code health, /improve-codebase-architecture, is not measured": {
        "en": [r"/improve-codebase-architecture", r"\bnot (?:been )?measured\b|\bunmeasured\b"],
        "ru": [r"/improve-codebase-architecture", r"не\s+измер"]},
}


@pytest.mark.parametrize("lang", LANGS)
def test_every_basis_the_manual_dropped_is_in_the_readme(lang):
    bs = blocks(bases(lang))
    absent = [name for name, pats in BASES.items()
              if not any(all(re.search(p, s, re.I) for p in pats[lang]) for b in bs for s in [b] + sentences(b))]
    assert not absent, f"{README[lang].name}, {len(absent)} basis(es) the manual dropped are not in its bases section:\n  " \
        + "\n  ".join(absent)


SHAPE = {
    "en": {"install": r"\binstall|\bset ?up\b", "every session": r"\bevery session\b|\beach session\b",
           "the routes": r"\broutes?\b", "the Pocock skills": r"\bPocock\b", "between sessions": r"\bbetween sessions\b",
           "don't": r"\bdon'?t\b", "no 'flow'": lambda t: not re.search(r"\bflows?\b", t, re.I)},
    "ru": {"установка": r"установк|настройк", "каждая сессия": r"кажд\w*\s+сесси", "маршруты": r"маршрут",
           "скиллы Pocock": r"Pocock|Покок", "между сессиями": r"между\s+сесси",
           "не делайте": r"не\s+делайте|чего\s+не\s+делать|нельзя", "без «поток»": lambda t: not re.search(r"поток", t, re.I)},
}


@pytest.mark.parametrize("lang", LANGS)
def test_the_readme_line_describing_the_manual_matches_its_shape(lang):
    lines = [l.strip() for l in README[lang].read_text().splitlines() if re.match(r"\s*docs/manual(?:\.ru)?\.md\s", l)]
    assert lines, f"{README[lang].name} has no line describing docs/manual.md"
    gaps = missing(lines[0], SHAPE[lang])
    assert not gaps, f"{README[lang].name}'s line describing the manual lacks: {gaps}\n  {lines[0]}"


def test_agents_md_says_where_a_not_measured_note_goes():
    ss = [s for b in blocks(AGENTS.read_text()) for s in sentences(b)]
    note = r"\bnot measured\b|\bnot been measured\b|\bhas not measured\b|\bunmeasured\b"
    said = [s for s in ss if re.search(note, s, re.I) and re.search(r"\bREADME\b", s) and re.search(r"CHANGELOG", s)
            and re.search(r"\bnever\b|\bnot\b[^.;]*\bin\b", s, re.I) and re.search(r"\bmanual\b", s, re.I)
            and re.search(r"\bshipped\b|\bships\b", s, re.I)]
    assert said, ("AGENTS.md does not say that a \"not measured\" note goes in the README or the CHANGELOG, never in "
                  "the manual or in shipped text:\n  " + "\n  ".join(short(s) for s in with_all(ss, note)))

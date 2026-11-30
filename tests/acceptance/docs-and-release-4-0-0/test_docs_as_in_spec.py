"""#9, criterion 1: README, manual and their `.ru.md` twins as in #2 — no "no hooks"; the terminal
named as verified and other surfaces as "not verified"; the command map points to `/harness:start`
instead of being repeated; review "after a model upgrade"; no `/retro` or `/implement` routes.

How each is read:
- "no hooks" is any negation whose list of what the kit leaves out includes hooks ("No agents,
  hooks or rulebooks", "Ни агентов, ни хуков"), not only the two words.
- The surfaces are #2's (Out of Scope): the terminal verified; VS Code, desktop, Remote Control and
  Windows "not verified", marked in the README — so in `README.md` and its twin.
- The command map is repeated when a table sends the reader to three or more of the commands
  `/harness:start` routes to (#2), in a cell after the first, from rows that start from a situation.
  A list of the commands with what each does is not a map, so a row whose first cell names a command
  or a skill (#12's table of the Pocock skills, saying where each sits on the routes) is not read; a
  walkthrough in prose is not checked.
- Review "after a model upgrade": no calendar cadence anywhere ("every 3–6 months", "every few
  months", "раз в несколько месяцев"), and each document still names the upgrade as the moment.
- `/retro`, `/implement` and `/implement-spec` are named nowhere in the four documents except the
  README's *How we work — and why* and its twin: that section records the bases of the flow, where
  a tool is cited, not routed to (`/retro` is cited there as a source). Everywhere else a reader
  takes a command named in these documents as one to type."""
import re

from docs400 import (AUDIT_PHRASE, CADENCE, DOCS, MAP, NEXT, NO_HOOKS, NOT_VERIFIED, READMES, RETIRED_ROUTES, SLASH,
                     SURFACES, TERMINAL, UPGRADE, VERIFIED, WHY, lang, read, section_span, sentences, short, tables,
                     units)


# a row keyed by a command or a skill: its first cell names one (`/to-spec`, `grilling`)
KEYED = re.compile(r"`/?[a-z][\w:-]*`|(?<![\w.-])/[a-z][\w-]*")


def test_no_doc_says_the_kit_has_no_hooks():
    hits = [f"{doc}: {short(u)}" for doc in DOCS for u in units(read(doc)) if NO_HOOKS[lang(doc)].search(u)]
    assert not hits, "the docs still say the kit ships no hooks, while it ships the SessionStart hook:\n  " \
        + "\n  ".join(hits)


def test_readme_names_the_terminal_verified_and_other_surfaces_not_verified():
    problems = []
    for doc in READMES:
        lg, us = lang(doc), units(read(doc))
        if not any(TERMINAL[lg].search(s) and VERIFIED[lg].search(s) for u in us for s in sentences(u)):
            problems.append(f"{doc}: no sentence names the terminal as verified")
        marked = [u for u in us if NOT_VERIFIED[lg].search(u)]
        missing = [name for name, pat in SURFACES.items() if not any(re.search(pat, u, re.I) for u in marked)]
        if missing:
            problems.append(f"{doc}: not marked \"not verified\": {missing}")
    assert not problems, "\n".join(problems)


def test_command_map_points_to_start_and_is_not_repeated():
    problems = []
    for doc in DOCS:
        text, lg = read(doc), lang(doc)
        for t in tables(text):
            routed = sorted({c for row in t if not KEYED.search(row[0])
                             for cell in row[1:] for c in SLASH.findall(cell) if c in MAP})
            if len(routed) >= 3:
                problems.append(f"{doc}: a table repeats the command map ({len(routed)} routes: {routed}); "
                                f"first row: {' | '.join(t[0])}")
        if not any("/harness:start" in u and NEXT[lg].search(u) for u in units(text)):
            problems.append(f"{doc}: nothing points to /harness:start for the command to type next")
    assert not problems, "\n".join(problems)


def test_review_comes_after_a_model_upgrade_not_on_a_calendar():
    problems = []
    for doc in DOCS:
        text, lg = read(doc), lang(doc)
        problems += [f"{doc}: a calendar cadence: {short(u)}" for u in units(text) if CADENCE[lg].search(u)]
        if not any(AUDIT_PHRASE in u and UPGRADE[lg].search(u) for u in units(text)):
            problems.append(f"{doc}: no line says to {AUDIT_PHRASE!r} after a model upgrade")
    assert not problems, "\n".join(problems)


def test_no_retro_or_implement_routes():
    hits = []
    for doc in DOCS:
        lines = read(doc).splitlines()
        span = section_span("\n".join(lines), WHY[doc]) if doc in WHY else None
        for i, line in enumerate(lines):
            if span and span[0] <= i < span[1]:
                continue
            for m in RETIRED_ROUTES.finditer(line):
                hits.append(f"{doc}:{i + 1}: {m.group(0)}: {short(line.strip())}")
    assert not hits, "the docs still name /retro or /implement outside the README's record of bases:\n  " \
        + "\n  ".join(hits)

"""#12, *Shape of the manual*.

- The manual, in English and in Russian, has these sections in this order: install and the setup
  session; every session; routes; the Pocock skills table; between sessions; don't; one link to the
  README's *How we work — and why*.
- The English and Russian manuals have the same sections and the same routes.
- The manual uses "route" for a path through sessions and commands, and "flow" only for the flow text.

The last section is "one link": the section holds exactly one link, and it goes to the README's
*How we work — and why* (the English README from the English manual, `README.ru.md` from the
Russian one; by anchor or by the link's text). "The same routes" is read as the same number of
routes, in the same order, each naming the same commands. "Flow" in the Russian manual is «поток»,
which the README.ru.md calls the flow text: «текст потока»."""
import re

import pytest

from manual41 import LANGS, MANUAL, ORDER, h2, kind, kinds, routes, sections_of, short

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
README_TARGET = {"en": r"(?:\.\./)?README\.md", "ru": r"(?:\.\./)?README\.ru\.md"}
BASES_REF = {"en": r"how-we-work|How we work", "ru": r"как-работать|Как работать|%D0%BA%D0%B0%D0%BA"}


@pytest.mark.parametrize("lang", LANGS)
def test_the_manual_has_the_sections_in_order(lang):
    got = kinds(lang)
    unknown = [h for h, _ in h2(MANUAL[lang].read_text()) if kind(h, lang) is None]
    assert got == ORDER, (f"{MANUAL[lang].name}: the sections are {got}, not {ORDER}"
                          + (f"; headings that are none of them: {unknown}" if unknown else ""))


@pytest.mark.parametrize("lang", LANGS)
def test_the_last_section_is_one_link_to_the_readme_bases(lang):
    last = sections_of(lang, "link")
    assert last, f"{MANUAL[lang].name} has no last section linking to the README's bases"
    links = LINK.findall(last)
    assert len(links) == 1, f"{MANUAL[lang].name}: the last section holds {len(links)} links, not one: {links}"
    text, target = links[0]
    assert re.fullmatch(README_TARGET[lang] + r"(?:#\S*)?", target), \
        f"{MANUAL[lang].name}: the last section's link goes to {target}, not to {README_TARGET[lang]}"
    assert re.search(BASES_REF[lang], target + " " + text, re.I), \
        f"{MANUAL[lang].name}: the last section's link does not lead to the README's bases: [{text}]({target})"


COMMAND = re.compile(r"(?<![\w.~$}-])/[a-z][\w-]*(?::[\w-]+)?(?![\w/-])")


def route_commands(lang):
    return [sorted(set(COMMAND.findall(t))) for _, t in routes(lang)]


def test_english_and_russian_have_the_same_sections_and_routes():
    assert kinds("en") == kinds("ru"), f"sections differ: en {kinds('en')}, ru {kinds('ru')}"
    en, ru = route_commands("en"), route_commands("ru")
    assert en, "the English manual has no routes"
    assert len(en) == len(ru), f"the English manual has {len(en)} routes, the Russian one {len(ru)}"
    differ = [(i + 1, a, b) for i, (a, b) in enumerate(zip(en, ru)) if a != b]
    assert not differ, "routes name different commands (route, en, ru):\n  " + "\n  ".join(map(str, differ))


def test_flow_only_for_the_flow_text_and_route_for_a_path():
    problems = []
    en = MANUAL["en"].read_text()
    stray = [short(m.group(0), 120) for m in re.finditer(r"[^.\n]*\bflows?\b[^.\n]*", en, re.I)
             if re.search(r"\bflows?\b(?!\s+text\b)", m.group(0), re.I)]
    problems += [f"manual.md: 'flow' not as the flow text: {s}" for s in stray]
    if not re.search(r"\broutes?\b", en, re.I):
        problems.append("manual.md never says 'route'")
    ru = MANUAL["ru"].read_text()
    stray = [short(m.group(0), 120) for m in re.finditer(r"[^.\n]*поток\w*[^.\n]*", ru, re.I)
             if re.search(r"(?<!текст )(?<!текста )(?<!тексту )(?<!текстом )(?<!тексте )поток\w*", m.group(0), re.I)]
    problems += [f"manual.ru.md: «поток» не как текст потока: {s}" for s in stray]
    if not re.search(r"маршрут", ru, re.I):
        problems.append("manual.ru.md never says «маршрут»")
    assert not problems, "\n".join(problems)

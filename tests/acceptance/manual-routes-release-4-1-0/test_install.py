"""#12, *Install*: the install section names both plugins; the user settings with the `/tdd` deny; the
phrase "set up Claude Code harness in this project"; `/setup-matt-pocock-skills`, with GitHub issues
recommended and `.scratch/` as the alternative.

The install section is the manual's first section (`manual41.KINDS`). The phrase is typed as is, so
the Russian manual carries it in English too.

Already true at the commit these tests were written on, in the section the manual calls *Setup*
(*Установка*): the test holds the rewrite to it."""
import re

import pytest

from manual41 import LANGS, MANUAL, blocks, missing, sections_of

CHECKS = {
    "en": {
        "the harness plugin": r"harness@claude-code-harness",
        "the mattpocock-skills plugin": r"/plugin install mattpocock-skills\b|mattpocock-skills@",
        "the user settings": r"~/\.claude/settings\.json|\buser settings\b",
        "the `/tdd` deny": r"\"deny\"[^\]]*Skill\(mattpocock-skills:tdd\)",
        "the setup phrase": r"set up Claude Code harness in this project",
        "`/setup-matt-pocock-skills`": r"/setup-matt-pocock-skills",
        "GitHub issues recommended": r"GitHub issues[^.;]{0,20}\brecommended\b|\brecommended\b[^.;]{0,30}GitHub issues",
        "`.scratch/` as the alternative": r"\.scratch/",
    },
    "ru": {
        "the harness plugin": r"harness@claude-code-harness",
        "the mattpocock-skills plugin": r"/plugin install mattpocock-skills\b|mattpocock-skills@",
        "the user settings": r"~/\.claude/settings\.json|пользовательск\w+\s+настройк",
        "the `/tdd` deny": r"\"deny\"[^\]]*Skill\(mattpocock-skills:tdd\)",
        "the setup phrase": r"set up Claude Code harness in this project",
        "`/setup-matt-pocock-skills`": r"/setup-matt-pocock-skills",
        "GitHub issues recommended": r"(?:GitHub issues|issues в GitHub)[^.;]{0,30}рекоменд|рекоменд\w*[^.;]{0,30}(?:GitHub issues|issues в GitHub)",
        "`.scratch/` as the alternative": r"\.scratch/",
    },
}


@pytest.mark.parametrize("lang", LANGS)
def test_the_install_section_names_what_to_install_and_say(lang):
    text = sections_of(lang, "install")
    assert text, f"{MANUAL[lang].name} has no install section"
    gaps = missing(" ".join(blocks(text)), CHECKS[lang])
    assert not gaps, f"{MANUAL[lang].name}'s install section lacks: {gaps}"
    setup = [b for b in blocks(text) if "/setup-matt-pocock-skills" in b]
    both = [b for b in setup if re.search(r"GitHub issues|issues в GitHub", b) and ".scratch/" in b]
    assert both, f"{MANUAL[lang].name} names `/setup-matt-pocock-skills` without the tracker choice: {setup}"

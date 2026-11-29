"""#4, criterion 4: setup writes the marker; the language line reads "headings English, content in
the project's language" (#2, user story 31: headings are anchors the kit's commands find)."""
import re

from setupshape import MARKER, ROOT_TEMPLATE, SKILL, flat

LANGUAGE = re.compile(
    r"headings\W+(?:\w+\W+){0,2}English\W+(?:\w+\W+){0,3}content\W+(?:\w+\W+){0,3}project['’]?s\W+language",
    re.I)


def test_setup_writes_the_marker():
    in_template = MARKER in ROOT_TEMPLATE.read_text().splitlines()
    in_skill = MARKER in SKILL.read_text()
    assert in_template or in_skill, (f"neither the root template (as its own line) nor SKILL.md "
                                     f"carries the marker {MARKER!r}")


def test_language_line_reads_headings_english_content_in_the_projects_language():
    text = flat(SKILL.read_text()) + " " + flat(ROOT_TEMPLATE.read_text())
    assert LANGUAGE.search(text), "no line saying headings are English and content is in the project's language"

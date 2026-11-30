"""#9, criterion 4: CHANGELOG 4.0.0 names the breaking changes (the flow leaves the template,
`trajectory` is removed) and how a project moves (translation).

The entry is the `## [4.0.0]` heading of `CHANGELOG.md` up to the next version. In it: the word
"breaking"; a list item or paragraph where the flow (or *How we work* / *Project knowledge*) leaves
the template; one where `trajectory` is removed; and translation, the way a project moves."""
import re

from docs400 import VERSION, changelog_entry, units

NEED = {
    "the changes named as breaking": lambda us: any(re.search(r"\bbreaking\b", u, re.I) for u in us),
    "the flow leaves the template": lambda us: any(
        re.search(r"\bflow\b|How we work|Project knowledge", u, re.I) and re.search(r"\btemplate", u, re.I)
        and re.search(r"no longer|\bleaves?\b|\bleft\b|\bout of\b|\bremoved\b|\bdrops?\b|\bdropped\b|\bmoved?\b"
                      r"|\bmoves\b|\bgone\b", u, re.I) for u in us),
    "trajectory removed": lambda us: any(
        re.search(r"\btrajectory\b", u) and re.search(r"\bremoved\b|\bgone\b|\bfold(?:s|ed)?\b|\babsorb|\bmerged\b"
                                                     r"|no longer|\bretired\b", u, re.I) for u in us),
    "how a project moves: translation": lambda us: any(re.search(r"\btranslat", u, re.I) for u in us),
}


def test_changelog_4_0_0_names_the_breaking_changes_and_translation():
    entry = changelog_entry()
    assert entry is not None, f"CHANGELOG.md has no {VERSION} entry"
    us = units(entry)
    gaps = [name for name, ok in NEED.items() if not ok(us)]
    assert not gaps, f"CHANGELOG {VERSION} lacks: {gaps}"

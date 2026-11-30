"""#12, *What the manual leaves out*.

- The manual carries no measurement numbers, no justifications and no "not measured" notes.
- No document a user reads names `/implement`, `/implement-spec`, `/retro` or `/ask-matt`. The one
  exception is `/retro` and `/implement` inside the README's record of bases.
- Pocock skills are named by their short names; `/mattpocock-skills:code-review` keeps its full name.

A measurement number is a count of runs ("7 of 9", «7 из 9», "7/9"), a factor ("11×"), a percentage, a
sample size ("N=3") or a score difference ("within 0.05"). A justification or a "not measured" note is
a sentence that gives a reason ("because", "why", "for the same reason") or talks about measuring or
the lab; "what changed and why" (the commit message) is not a reason, and the manual's last section —
the one link to the README's bases — is not read. The README's record of bases is *How we work — and
why* and its twin. `Skill(mattpocock-skills:tdd)` in the user settings is a permission rule, not a
name a user types (#11 reads it the same way)."""
import re

import pytest

from manual41 import (BASES_HEADING, LANGS, MANUAL, README, blocks, h2, kind, rel, section, sentences, shipped,
                      short)

NUMBERS = {
    "en": r"\b\d+(?:\s*(?:–|-|to)\s*\d+)?\s+(?:of|out of)\s+\d+\b|\b\d+/\d+\b(?!/)"
          r"|\d+(?:[.,]\d+)?(?:\s*[–-]\s*\d+(?:[.,]\d+)?)?\s*×|[+]?\d+(?:[.,]\d+)?\s*%|\bN\s*=\s*\d|\bwithin \d+[.,]\d+",
    "ru": r"\b\d+(?:\s*(?:–|-)\s*\d+)?\s+из\s+\d+\b|\b\d+/\d+\b(?!/)"
          r"|\d+(?:[.,]\d+)?(?:\s*[–-]\s*\d+(?:[.,]\d+)?)?\s*×|[+]?\d+(?:[.,]\d+)?\s*%|\bN\s*=\s*\d|в\s+пределах\s+\d",
}
REASONS = {
    "en": r"\bbecause\b|(?<!\band )\bwhy\b|\breason\b|\bin the lab\b|\bmeasur\w*|\bnot verified\b|\bnot modell?ed\b"
          r"|\bstud(?:y|ies)\b",
    "ru": r"потому\s+что|поскольку|(?<!и )почему|по\s+той\s+же\s+причине|в\s+лаборатории|измер\w*|замер\w*"
          r"|не\s+проверен\w*|не\s+моделир\w*",
}


def body_without_link(lang) -> str:
    return "\n".join(t for h, t in h2(MANUAL[lang].read_text()) if kind(h, lang) != "link")


@pytest.mark.parametrize("lang", LANGS)
def test_the_manual_carries_no_numbers_justifications_or_not_measured_notes(lang):
    text = body_without_link(lang)
    nums = [f"{m.group(0)!r} in: {short(s, 140)}" for b in blocks(text) for s in sentences(b)
            for m in re.finditer(NUMBERS[lang], s)]
    why = [short(s, 160) for b in blocks(text) for s in sentences(b)
           if re.search(REASONS[lang], s.replace(BASES_HEADING[lang], ""), re.I)]
    assert not nums and not why, (f"{MANUAL[lang].name} carries {len(nums)} measurement number(s) and "
                                  f"{len(why)} justification(s) or not-measured note(s):\n  "
                                  + "\n  ".join(nums[:15] + why[:15]))


RETIRED = re.compile(r"(?<![\w.-])/(?:mattpocock-skills:)?(implement-spec|implement|retro|ask-matt)(?![\w-])")
EXCEPT_IN_BASES = {"implement", "retro"}


def user_docs():
    return [*MANUAL.values(), *README.values(), *shipped()]


def test_no_document_a_user_reads_names_the_retired_commands():
    hits = []
    for p in user_docs():
        text = p.read_text()
        lang = "ru" if p == README["ru"] else "en"
        bases = section(text, BASES_HEADING[lang]) if p in README.values() else None
        for i, line in enumerate(text.splitlines(), 1):
            for m in RETIRED.finditer(line):
                if bases and m.group(1) in EXCEPT_IN_BASES and line in bases.splitlines():
                    continue
                hits.append(f"{rel(p)}:{i}: {m.group(0)}")
    assert not hits, "a document a user reads names a retired command:\n  " + "\n  ".join(hits)


FULL = re.compile(r"(?<![\w(-])/?mattpocock-skills:(?!code-review(?![\w-]))[\w-]+")


def test_pocock_skills_go_by_short_names_and_code_review_keeps_its_full_name():
    hits = [f"{rel(p)}:{i}: {m.group(0)}" for p in [*MANUAL.values(), *README.values()]
            for i, line in enumerate(p.read_text().splitlines(), 1) for m in FULL.finditer(line)]
    assert not hits, "a Pocock skill is named by its full name:\n  " + "\n  ".join(hits)
    bare = [rel(p) for p in MANUAL.values() if "/mattpocock-skills:code-review" not in p.read_text()]
    assert not bare, f"the manual does not name `/mattpocock-skills:code-review` by its full name: {bare}"

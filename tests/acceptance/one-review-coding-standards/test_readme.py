"""#13, *README*, in English and in Russian (`README.ru.md` says what `README.md` says):

- *How we work — and why* (*Как работать — и почему*) names one review for an ordinary change and
  `/harness:check` for a risky one, with its basis, and says the choice is not measured.
- The file table's row for `CODING_STANDARDS.md` says what the file holds and who writes it, not that
  it decides the review.

The review's entry in *How we work — and why* is the block that names both
`/mattpocock-skills:code-review` and `/harness:check`. Its basis is ADR 0004's: the same review in
every project — named as such, or by the ADR. Who writes the file is `/harness:wrap` (#13, *What to
build*). The manual is #12's, out of scope here."""
import re

import pytest

from onereview import (BUILTIN, CHECK_CMD, CS, POCOCK, README, README_RU, WRAP_CMD, blocks, decides_review,
                       missing, review_conditions, ru_chooses_review, section, sentences, short, table_rows,
                       with_all)

LANG = {
    "en": {
        "file": README,
        "how_we_work": r"How we work",
        "risky": r"\brisk",
        "not measured": r"\bnot (?:been )?measured\b|\bunmeasured\b|\bhas(?:n't| not) (?:been )?measured\b",
        "basis": r"ADR\s*0004|adr/0004|\bevery project\b|\bacross projects\b|\ball projects\b|\bany project\b"
                 r"|\bsame review\b",
        "holds": r"\bjudge?ments?(?:\s+calls?)?\b",
        "chooses": lambda t: review_conditions(t) + [s for s in sentences(t) if decides_review(s)
                                                     or re.search(r"\bwhich review\b", s, re.I)],
    },
    "ru": {
        "file": README_RU,
        "how_we_work": r"Как работать",
        "risky": r"рискован|\bриск",
        "not measured": r"(?<!\w)не\s+измер\w*",
        "basis": r"ADR\s*0004|adr/0004|(?<!\w)(?:в|во|для)\s+(?:каждом|каждого|всех|любом|любого)\s+проект\w*"
                 r"|(?<!\w)одно\s+и\s+то\s+же\s+ревью|(?<!\w)одинаков\w*\s+ревью|ревью\s+одинаков\w*",
        "holds": r"суждени",
        "chooses": lambda t: ru_chooses_review(t) + [s for s in sentences(t) if re.search(r"какое ревью", s, re.I)],
    },
}


def review_entry(lang: str) -> str:
    cfg = LANG[lang]
    sec = section(cfg["file"].read_text(), cfg["how_we_work"])
    assert sec, f"{cfg['file'].name} has no section {cfg['how_we_work']!r}"
    entries = with_all(blocks(sec), POCOCK, CHECK_CMD)
    assert entries, (f"{cfg['file'].name}: *{cfg['how_we_work']}* has no entry naming "
                     "`/mattpocock-skills:code-review` and `/harness:check`")
    return entries[0]


@pytest.mark.parametrize("lang", list(LANG))
def test_how_we_work_names_one_review_and_check_for_a_risky_change(lang):
    cfg = LANG[lang]
    entry = review_entry(lang)
    gaps = missing(entry, {
        "`/harness:check` for a risky change": lambda t: bool(re.search(CHECK_CMD, t) and re.search(cfg["risky"], t, re.I)),
        "the basis of one review: the same in every project (ADR 0004)": cfg["basis"],
        "the choice is not measured": cfg["not measured"],
        "no built-in `/code-review`": lambda t: not re.search(BUILTIN, t),
        "not chosen by whether `CODING_STANDARDS.md` exists": lambda t: not cfg["chooses"](t),
    })
    assert not gaps, f"{cfg['file'].name}, *{cfg['how_we_work']}*: the review entry lacks: {gaps}\n  {entry}"


@pytest.mark.parametrize("lang", list(LANG))
def test_file_table_row_says_what_coding_standards_holds_and_who_writes_it(lang):
    cfg = LANG[lang]
    rows = table_rows(cfg["file"].read_text(), CS)
    assert rows, f"{cfg['file'].name} has no file-table row for `CODING_STANDARDS.md`"
    row = rows[0]
    gaps = missing(row, {
        "what it holds: judgement calls": cfg["holds"],
        "who writes it: `/harness:wrap`": WRAP_CMD,
        "not that it decides the review": lambda t: not cfg["chooses"](t),
    })
    assert not gaps, f"{cfg['file'].name}: the row for `CODING_STANDARDS.md` lacks: {gaps}\n  {short(row, 400)}"

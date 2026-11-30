"""#12's constraints on the manual, in English and in Russian.

From ADR 0004 (#13):
- The manual names one review for an ordinary change, `/mattpocock-skills:code-review`, and
  `/harness:check` for a risky one; it does not choose the review by whether `CODING_STANDARDS.md`
  exists, and it says `/harness:wrap` catches a judgement call for `CODING_STANDARDS.md`.

From ADR 0005 (#16):
- The manual says a substantive change, one that gets a review, is built on its own branch, committed
  before its review and arrives as a pull request, and a trivial change is committed to the main
  branch without a review. It names which command creates the branch on each route (`/harness:task`,
  `/harness:tests`, `/harness:bugfix`), that `/harness:wrap` opens the pull request, and that merging
  closes the ticket or spec.
- The manual's review step says how findings are handled: reproduce each, fix every real one in this
  change, reject the rest in one sentence each (#14).

"Chooses the review by whether `CODING_STANDARDS.md` exists" is a sentence that names a review command
and makes it depend on the file being there or not ("when the repository has a `CODING_STANDARDS.md`",
"если в репозитории есть `CODING_STANDARDS.md`"), or names the built-in `/code-review` for an ordinary
change. "Which command creates the branch on each route" is read on the routes: a session of a route (a
numbered item, or a paragraph) that names the command says that it creates the branch."""
import re

import pytest

from manual41 import (CHECK_CMD, CRITERION, CS, FINDINGS, LANGS, MANUAL, MERGE, PR, POCOCK_REVIEW, WRAP_CMD, best,
                      blocks, cmd, in_order, routes, sentences, short, with_all)

RISKY = {"en": r"\brisk|\bhigh-stakes\b|\bsecurity\b", "ru": r"риск|безопасност"}
HAS_CS = {
    "en": rf"\b(?:when|if|where|unless)\b[^.;|]*?\b(?:has|have|keeps|is|exists|without|no)\b[^.;|]*?{CS}"
          rf"|{CS}[^.;|]*?\b(?:exists?|is present|is absent|is missing)\b|\bwhen it has none\b|\bif there is none\b",
    "ru": rf"(?:если|когда|где)(?!\w)[^.;|]*?(?:есть|нет|существует|отсутствует)[^.;|]*?{CS}"
          rf"|{CS}[^.;|]*?(?:если|когда)(?!\w)[^.;|]*?(?:есть|нет)|если\s+его\s+нет",
}
BUILTIN = cmd("/code-review")
JUDGEMENT = {"en": r"\bjudge?ments?(?:\s+calls?)?\b", "ru": r"суждени|оценочн|judge?ment"}


@pytest.mark.parametrize("lang", LANGS)
def test_one_review_by_risk_not_by_coding_standards(lang):
    bs = blocks(MANUAL[lang].read_text())
    named = with_all(bs, POCOCK_REVIEW, CHECK_CMD, RISKY[lang])
    assert named, f"{MANUAL[lang].name} names no review: `/mattpocock-skills:code-review`, and `/harness:check` for a risky change"
    chooses = [short(s) for b in bs for s in sentences(b)
               if re.search(f"{POCOCK_REVIEW}|{BUILTIN}", s) and re.search(HAS_CS[lang], s, re.I)]
    assert not chooses, f"{MANUAL[lang].name} chooses the review by whether `CODING_STANDARDS.md` exists:\n  " + "\n  ".join(chooses)
    builtin = [short(b) for b in bs if re.search(BUILTIN, b) and "REVIEW.md" not in b]
    assert not builtin, f"{MANUAL[lang].name} sends a review to the built-in `/code-review`:\n  " + "\n  ".join(builtin)


@pytest.mark.parametrize("lang", LANGS)
def test_wrap_catches_a_judgement_call_for_coding_standards(lang):
    hits = with_all(blocks(MANUAL[lang].read_text()), WRAP_CMD, CS, JUDGEMENT[lang])
    assert hits, f"{MANUAL[lang].name} does not say `/harness:wrap` catches a judgement call for `CODING_STANDARDS.md`"


@pytest.mark.parametrize("lang", LANGS)
def test_the_branch_and_pull_request_criterion(lang):
    bs = blocks(MANUAL[lang].read_text())
    near, gaps = best(bs, CRITERION[lang])
    assert not gaps, f"{MANUAL[lang].name} does not state ADR 0005's criterion in one place; nearest lacks {gaps}:\n  {short(near or '', 500)}"


CREATES = {"en": r"\bcreat\w*\b[^.;]{0,60}?\bbranch|\bbranch\b[^.;]{0,30}?\bcreated\b|\bnew branch\b",
           "ru": r"созда\w*[^.;]{0,60}?ветк|ветк\w*[^.;]{0,30}?созда\w*|нов\w+\s+ветк"}


@pytest.mark.parametrize("lang", LANGS)
def test_the_manual_names_the_command_that_creates_the_branch_on_each_route(lang):
    texts = [t for _, t in routes(lang)]
    assert texts, f"{MANUAL[lang].name} has no routes"
    absent = []
    for c in ("/harness:task", "/harness:tests", "/harness:bugfix"):
        said = [b for t in texts for b in blocks(t) if re.search(cmd(c), b) and re.search(CREATES[lang], b, re.I)]
        if not said:
            absent.append(c)
    assert not absent, f"{MANUAL[lang].name}: no route says that these create the branch: {absent}"


@pytest.mark.parametrize("lang", LANGS)
def test_wrap_opens_the_pull_request_and_merging_closes(lang):
    bs = blocks(MANUAL[lang].read_text())
    opens = [b for b in bs if in_order(b, WRAP_CMD, PR[lang])]
    assert opens, f"{MANUAL[lang].name} does not say `/harness:wrap` opens the pull request"
    closes = {"en": r"\bmerg\w*\b[^.;]*?\bclos\w*\b[^.;]*?\b(?:tickets?|specs?|issues?)\b"
                    r"|\b(?:tickets?|specs?)\b[^.;]*?\bclos\w*\b[^.;]*?\bmerg",
              "ru": rf"(?:{MERGE['ru']})\w*[^.;]*?закр\w*[^.;]*?(?:тикет|спек)"
                    rf"|(?:тикет|спек)\w*[^.;]*?закр\w*[^.;]*?(?:{MERGE['ru']})"}
    assert with_all(bs, closes[lang]), f"{MANUAL[lang].name} does not say that merging closes the ticket or spec"


@pytest.mark.parametrize("lang", LANGS)
def test_the_review_step_handles_findings(lang):
    bs = with_all(blocks(MANUAL[lang].read_text()), POCOCK_REVIEW + "|" + CHECK_CMD + r"|\breview|ревью")
    near, gaps = best(bs, FINDINGS[lang])
    assert not gaps, f"{MANUAL[lang].name}'s review step lacks: {gaps}\n  {short(near or '', 500)}"

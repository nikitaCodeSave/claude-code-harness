"""#16, *Records*.

- The README's *How we work — and why*, in English and in Russian, states the same criterion for a
  branch and a pull request as the flow text, with its basis (trunk-based development).
- `CHANGELOG.md` `## [Unreleased]` records #16 and #14 with why, and says that `/harness:task`'s prompt
  changed only in the branch and the commit, not re-measured.

"The same criterion as the flow text" is #16's criterion (`ownbranch.CRITERION`), stated in one
block with its basis, and the criterion it replaces — a pull request for a change that went through
a spec — gone from the section. The Russian README says it in Russian; its words are matched in
Russian. The CHANGELOG is read above its 4.0.0 heading, so the test holds once #12 releases
`[Unreleased]` as 4.1.0."""
import re

from ownbranch import (CRITERION, README, README_RU, SPEC_PR, above_4_0_0, best, blocks, cmd, missing, section,
                       sentences, short, with_all)

TRUNK = r"\btrunk-based\b"


def bases(path, heading) -> str:
    s = section(path.read_text(), heading)
    assert s, f"{path.name} has no section {heading!r}"
    return s


def test_readme_states_the_flow_text_criterion_with_its_basis():
    bs = blocks(bases(README, r"How we work — and why"))
    checks = {**CRITERION, "basis: trunk-based development": TRUNK}
    stated = [b for b in bs if not missing(b, checks)]
    near, gaps = best(bs, checks)
    assert stated, f"README's *How we work — and why* lacks, in one place: {gaps}\n  {short(near or '', 600)}"
    tied = [s for b in bs for s in sentences(b) if re.search(SPEC_PR, s, re.I)]
    assert not tied, f"README's *How we work — and why* still ties a pull request to a spec: {tied}"


RU_PR = r"pull request|пулл?-?реквест|\bPR\b|merge request"
RU_MAIN = r"(?:основн|главн)\w*\s+ветк\w*|\bmain\b|\btrunk\b"
RU_COMMIT = r"(?:коммит|закоммич)\w*"
RU_CRITERION = {
    "существенное изменение": r"существенн\w*|нетривиальн\w*",
    "которое проходит ревью": r"ревью",
    "строится в своей ветке": r"(?:сво|собственн|отдельн)\w*\s+ветк\w*|ветк\w*\s+(?:сво|собственн)\w*",
    "коммитится до своего ревью": rf"{RU_COMMIT}[^.;]*?(?:\bдо\b|\bперед\b)\s+(?:\w+\s+)?ревью",
    "приходит pull request'ом": RU_PR,
    "тривиальное изменение": r"(?<!\w)тривиальн\w*",
    "коммитится в основную ветку": rf"{RU_COMMIT}[^.;]*?(?:{RU_MAIN})",
    "без ревью": r"\bбез\s+ревью\b",
    "основание: trunk-based development": TRUNK,
}
RU_SPEC_PR = rf"через\s+спек\w*[^.;]*?(?:{RU_PR})|(?:{RU_PR})[^.;]*?через\s+спек\w*"


def test_readme_ru_states_the_flow_text_criterion_with_its_basis():
    bs = blocks(bases(README_RU, r"Как работать — и почему"))
    stated = [b for b in bs if not missing(b, RU_CRITERION)]
    near, gaps = best(bs, RU_CRITERION)
    assert stated, f"README.ru.md, *Как работать — и почему*, lacks, in one place: {gaps}\n  {short(near or '', 600)}"
    tied = [s for b in bs for s in sentences(b) if re.search(RU_SPEC_PR, s, re.I)]
    assert not tied, f"README.ru.md, *Как работать — и почему*, still ties a pull request to a spec: {tied}"


WHY = r"\bwhy\b|\bbecause\b"


def test_changelog_records_16_and_14_with_why():
    bs = blocks(above_4_0_0())
    for n in ("#16", "#14"):
        named = [b for b in bs if re.search(rf"{n}(?!\d)", b)]
        assert named, f"CHANGELOG.md, above 4.0.0, does not record {n}"
        assert with_all(named, WHY), f"CHANGELOG.md records {n} without why:\n  " + "\n  ".join(short(b) for b in named)


def test_changelog_says_task_prompt_changed_only_in_branch_and_commit_not_re_measured():
    bs = blocks(above_4_0_0())
    checks = {
        "`/harness:task`'s prompt": lambda t: bool(re.search(cmd("/harness:task"), t)) and bool(re.search(r"\bprompt\b", t, re.I)),
        "changed only": r"\bonly\b",
        "in the branch": r"\bbranch",
        "and the commit": r"\bcommit",
        "not re-measured": lambda t: any(re.search(r"\bre-?measur\w*|\bmeasured again\b", s, re.I) and
                                         re.search(r"\bnot\b|n't\b|\bno\b|\bwithout\b|\bnever\b", s, re.I)
                                         for s in sentences(t)),
    }
    near, gaps = best(with_all(bs, r"/harness:task") or bs, checks)
    assert not gaps, f"CHANGELOG.md, above 4.0.0, lacks: {gaps}\n  {short(near or '', 600)}"

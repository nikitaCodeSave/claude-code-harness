"""#15: `/harness:skill` rests on the operation's primary sources as well as on the session's
trajectory, and what the sources add enters the skill only once checked in the pass, or marked
unchecked there.

Expected values come from #15: its acceptance criteria and its fixed interface (the file
`plugins/harness/skills/skill/SKILL.md`, frontmatter included, and the closing line verbatim). The
command is read as the model meets it when typed; the documents as a reader meets them. The #7
contract (write or shorten, one pass with no loop, no helpers named) stays with
`tests/acceptance/wrap-five-steps-and-skill/`.

The release checks hold before and after #12 releases 4.1.0: the change sits in the section above
4.0.0, `[Unreleased]` or the release that follows, and the change carries no version of its own."""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SKILL = REPO / "plugins" / "harness" / "skills" / "skill" / "SKILL.md"
CLOSING = "One pass: show me the new skill or the diff to the existing one, and commit it when I confirm."


def flat(text: str) -> str:
    return " ".join(text.split())


def split_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def description() -> str:
    fm = split_frontmatter(SKILL.read_text())[0]
    m = re.search(r"(?m)^description:\s*(.+)$", fm)
    return m.group(1) if m else ""


def body() -> str:
    return flat(split_frontmatter(SKILL.read_text())[1])


def steps(text: str) -> list[str]:
    """Top-level numbered list items with what is nested under them, each flattened."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    for line in text.splitlines():
        if re.match(r"^\d+[.)]\s", line):
            cur = [line]
            out.append(cur)
        elif cur is not None and (line[:1] in (" ", "\t") or not line.strip()):
            cur.append(line)
        else:
            cur = None
    return [flat(" ".join(s)) for s in out]


def first_step() -> str:
    s = steps(split_frontmatter(SKILL.read_text())[1])
    assert s, f"{SKILL.relative_to(REPO)} has no numbered steps"
    return s[0]


def sentences(text: str) -> list[str]:
    """Whole sentences: a semicolon joins clauses of one sentence."""
    return re.split(r"(?<=[.!?])\s+", text)


# "read the ones this session did not" as well as "did not read" or "unread"
NOT_READ = (r"\b(?:did not|didn't|has not|hasn't|never)\b[^.]*\b(?:read|open)|\b(?:read|open)\w*\b[^.]*\b(?:did not|didn't|has not|hasn't|never)\b"
            r"|\bunread\b|\bnot (?:yet )?(?:read|opened)\b")


def missing(text: str, checks: dict[str, str]) -> list[str]:
    return [name for name, rx in checks.items() if not re.search(rx, text, re.I)]


# --- the command --------------------------------------------------------------------------------

def test_step_one_keeps_the_trajectory():
    s = first_step()
    gaps = missing(s, {"this session's tool calls": r"\btool calls?\b[^.]*\bthis session\b|\bthis session\b[^.]*\btool calls?\b",
                       "the shortest chain": r"\bshortest chain\b"})
    assert not gaps, f"step 1 lacks: {gaps}\n  {s}"


def test_step_one_reads_the_primary_sources_the_session_did_not():
    s = first_step()
    gaps = missing(s, {
        "primary sources": r"\bprimary sources?\b",
        "the product's documentation": r"\bdocumentation\b|\bdocs\b",
        "its changelog": r"\bchangelogs?\b",
        "specifications": r"\bspecifications?\b|\bspecs\b",
        "the ones this session did not read": NOT_READ,
    })
    assert not gaps, f"step 1 does not have the agent read the operation's primary sources; it lacks: {gaps}\n  {s}"


def test_what_the_sources_add_enters_only_checked_or_marked_unchecked():
    s = first_step()
    gaps = missing(s, {
        "a step or trap they add": r"\b(?:step|trap)s?\b[^.]*\b(?:add|bring|suggest)",
        "or a step they make redundant": r"\bredundant\b|\bobsolete\b|\bunneeded\b|\bsuperfluous\b",
        "checked in this pass": r"\bchecked\b[^.]*\b(?:this|the same) pass\b",
        "otherwise marked unchecked in the skill": r"\bunchecked\b|\bnot checked\b[^.]*\bmark",
    })
    assert not gaps, f"step 1 lets what the sources add into the skill without the check; it lacks: {gaps}\n  {s}"


def test_a_contradiction_with_work_done_is_reported_not_fixed():
    b = body()
    hits = [x for x in sentences(b) if re.search(r"\bcontradict|\bconflicts? with\b|\bdisagrees? with\b", x, re.I)]
    assert hits, f"/harness:skill says nothing about a source that contradicts work already done:\n  {b}"
    told = [x for x in hits if re.search(r"\btell me\b|\breport\b|\bshow me\b|\bsay so\b|\bname it\b", x, re.I)]
    assert told, f"a contradiction with work already done is not reported to the owner: {hits}"
    unfixed = [x for x in hits if re.search(
        r"\bnot\b[^.]*\b(?:fix|part of)|\bwithout (?:fixing|changing)\b|\bseparate\b|\bleave\b|\banother (?:change|pass|piece of work)\b",
        x, re.I)]
    assert unfixed, f"/harness:skill does not keep the fix out of the pass: {hits}"


def test_the_description_names_both_bases_and_the_trigger():
    d = description()
    gaps = missing(d, {
        "the session's tool calls": r"\btool calls?\b|\btrajector",
        "the operation's primary sources": r"\bprimary sources?\b",
        "an operation needed a second time": r"\bsecond time\b|\btwice\b|\bneeded again\b",
    })
    assert not gaps, f"the description lacks: {gaps}\n  {d}"


def test_the_closing_line_is_the_fixed_one_and_the_session_is_not_alone():
    b = body()
    assert CLOSING in b, f"the closing line is not, verbatim: {CLOSING}\n  {b}"
    alone = re.findall(r"[^.;:]*\bsession\b[^.;:]{0,40}\balone\b[^.;:]*|[^.;:]*\bonly (?:from )?this session\b[^.;:]*",
                       flat(SKILL.read_text()), re.I)
    assert not alone, f"/harness:skill still works from this session alone: {alone}"


def test_the_command_is_generic():
    t = SKILL.read_text()
    case = re.findall(r"https?://\S+|\b[\w-]+\.(?:com|io|dev|org)\b|@deprecated|\bmods?\b|render.site|\bband\b"
                      r"|plugin validate|\bmanifest\b|\bClaude Code release\b", t, re.I)
    assert not case, f"/harness:skill carries the case's specifics: {case}"
    pins = re.findall(r"\bv?\d+\.\d+\.\d+\b", t)
    assert not pins, f"/harness:skill pins a version: {pins}"


# --- documents that describe /harness:skill -----------------------------------------------------

def rows(path: Path) -> list[str]:
    return [flat(ln) for ln in path.read_text().splitlines() if ln.startswith("|") and "/harness:skill" in ln]


def test_the_readme_row_names_the_primary_sources():
    for name, rx in (("README.md", r"\bprimary sources?\b"), ("README.ru.md", r"первоисточник|первичн\w* источник")):
        r = rows(REPO / name)
        assert r, f"{name} has no table row describing /harness:skill"
        assert any(re.search(rx, x, re.I) for x in r), f"{name}'s /harness:skill row does not name the primary sources: {r}"


def blocks(text: str) -> list[str]:
    """Paragraphs and list items (with what is nested under them), each flattened."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    for line in text.splitlines():
        if not line.strip():
            cur = None
            continue
        if cur is None or re.match(r"^(?:[-*+]|\d+[.)])\s", line):
            cur = [line]
            out.append(cur)
        else:
            cur.append(line)
    return [flat(" ".join(b)) for b in out]


MANUAL_CHECKS = {
    "docs/manual.md": {
        "the primary sources": r"\bprimary sources?\b",
        "the ones the session did not read": NOT_READ,
        "taken in only once checked": r"\bchecked\b",
        "the rest marked unchecked": r"\bunchecked\b",
        "a contradiction with work already done reported": r"\bcontradict",
    },
    "docs/manual.ru.md": {
        "the primary sources": r"первоисточник|первичн\w* источник",
        "the ones the session did not read": r"\bне (?:открыва|открыл|чита|прочл|прочит|смотр)",
        "taken in only once checked": r"проверен|проверк",
        "the rest marked unchecked": r"непроверенн|не проверенн|не проверен",
        "a contradiction with work already done reported": r"противореч",
    },
}


def test_the_manual_describes_the_sources_the_check_and_the_contradiction():
    for name, checks in MANUAL_CHECKS.items():
        about = " ".join(b for b in blocks((REPO / name).read_text()) if "/harness:skill <" in b)
        assert about, f"{name} has no step that describes /harness:skill"
        gaps = missing(about, checks)
        assert not gaps, f"{name}'s /harness:skill step lacks: {gaps}\n  {about}"


ALONE = re.compile(r"\bsession(?:'s)?\b[^.;|]{0,40}\balone\b|\bonly (?:from )?(?:this|that) session\b"
                   r"|только (?:из|по) (?:этой|той) сесси|одной лишь сесси|из одной (?:этой|той) сесси", re.I)


def test_no_document_describes_skill_as_working_from_the_session_alone():
    files = [*(REPO / "plugins").rglob("*.md"), *(REPO / "docs").rglob("*.md"), REPO / "README.md", REPO / "README.ru.md"]
    hits = []
    for p in files:
        for b in blocks(p.read_text()):
            m = ALONE.search(b)
            if m and ("/harness:skill" in b or p == SKILL):
                hits.append(f"{p.relative_to(REPO)}: {m.group(0)}")
    assert not hits, f"a document still describes /harness:skill as working from the session alone: {hits}"


# --- release: folded into the release after 4.0.0 ----------------------------------------------

def changelog_sections() -> list[tuple[str, str]]:
    text = (REPO / "CHANGELOG.md").read_text()
    parts = re.split(r"(?m)^## \[([^\]]+)\][^\n]*\n", text)
    return list(zip(parts[1::2], parts[2::2]))


def test_the_changelog_records_the_change_above_4_0_0():
    secs = changelog_sections()
    heads = [h for h, _ in secs]
    assert "4.0.0" in heads, f"CHANGELOG.md has no 4.0.0 section: {heads}"
    above = " ".join(flat(s) for _, s in secs[: heads.index("4.0.0")])
    assert above, f"CHANGELOG.md has no section above 4.0.0: {heads}"
    gaps = missing(above, {
        "the command": r"/harness:skill",
        "the primary sources": r"\bprimary sources?\b",
        "checked or marked unchecked": r"\bunchecked\b",
        "not measured": r"\bnot measured\b|\bunmeasured\b|\bnot re-?measured\b",
    })
    assert not gaps, f"CHANGELOG.md, above 4.0.0, does not record #15; it lacks: {gaps}"


def test_the_change_carries_no_version_of_its_own():
    released = [h for h, _ in changelog_sections() if re.fullmatch(r"\d+\.\d+\.\d+", h)]
    version = json.loads((REPO / "plugins" / "harness" / ".claude-plugin" / "plugin.json").read_text())["version"]
    assert released and version == released[0], \
        f"plugin.json is {version} but the newest released CHANGELOG section is {released[:1]}: #15 is released by #12"

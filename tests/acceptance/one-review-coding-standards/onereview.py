"""Shared helpers for the acceptance tests of issue #13 (spec #10, ADR 0004): one review in every
project, `/mattpocock-skills:code-review`; `/harness:wrap` writes `CODING_STANDARDS.md`.

The interfaces under test are the ones the ticket names. *Shipped text* is, in #13's words, "the
flow text, the commands, the setup skill and the templates": `plugins/harness/hooks/flow.md`, every
`plugins/harness/skills/*/SKILL.md` and every file under `plugins/harness/skills/harness/templates/`.
A command is read as the model reads it when it is typed: its body. The setup skill is read by its
numbered sections (§2, §4). The README is read as a reader meets it, in English and in Russian: the
section *How we work — and why* (*Как работать — и почему*) and the file table's row for
`CODING_STANDARDS.md`.

Expected values come from #13's criteria and ADR 0004, never from the texts as they stand. Wording is
the builder's: prose wraps, and a rule may be a list item, a nested list or a paragraph, so text is
matched one block at a time — a top-level list item with what is nested under it, a paragraph, a
fenced block, a table — with its whitespace collapsed, and, where a block holds several rules, one
sentence at a time.

*Choosing the review by whether `CODING_STANDARDS.md` exists* is recognised in two shapes, both
from the texts #13 replaces: a review command conditioned on the file's presence or absence ("…
`/mattpocock-skills:code-review` when the repository has a `CODING_STANDARDS.md`, the built-in
`/code-review` when it has none"), and a sentence saying that the file's existence decides the
review ("whether it exists decides which review the flow runs", "the choice by
`CODING_STANDARDS.md`"). A sentence that denies the link ("no longer decides", "does not choose")
is not a choice.
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLUGIN = REPO / "plugins" / "harness"
FLOW = PLUGIN / "hooks" / "flow.md"
SKILLS = PLUGIN / "skills"
SETUP = SKILLS / "harness" / "SKILL.md"
TEMPLATES = SKILLS / "harness" / "templates"
START = SKILLS / "start" / "SKILL.md"
WRAP = SKILLS / "wrap" / "SKILL.md"
README = REPO / "README.md"
README_RU = REPO / "README.ru.md"


def shipped() -> list[Path]:
    """The flow text, the commands, the setup skill and the templates."""
    return sorted({FLOW, *SKILLS.glob("*/SKILL.md"), *(p for p in TEMPLATES.rglob("*") if p.is_file())})


def rel(path: Path) -> str:
    return str(path.relative_to(REPO))


def flat(text: str) -> str:
    """Prose wraps across lines; match it as one line."""
    return " ".join(text.split())


def split_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def body(path: Path) -> str:
    return split_frontmatter(path.read_text())[1]


def blocks(text: str) -> list[str]:
    """Top-level list items (with what is nested under them), paragraphs, fenced blocks and tables,
    each flattened to one line."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    fenced = False
    blank_before = True
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            if not fenced:
                cur = [line]
                out.append(cur)
            else:
                assert cur is not None
                cur.append(line)
                cur = None
            fenced = not fenced
            blank_before = False
            continue
        if fenced:
            assert cur is not None
            cur.append(line)
            continue
        if not line.strip():
            blank_before = True
            continue
        indented = line[:1] in (" ", "\t")
        top_item = re.match(r"^(?:[-*+]|\d+[.)])\s+", line)
        heading = line.startswith("#")
        if cur is None or top_item or heading or (blank_before and not indented):
            cur = [line]
            out.append(cur)
        else:
            cur.append(line)
        blank_before = False
    return [flat(" ".join(b)) for b in out]


def sentences(block: str) -> list[str]:
    """A block cut at sentence ends, at `;` and at table cell borders. A dot inside a name
    (`CODING_STANDARDS.md`) is not a sentence end: one is only a dot followed by whitespace."""
    return [s for s in re.split(r"(?<=[.!?])\s+|;\s*|\s*\|\s*", block) if s.strip()]


def section(text: str, heading: str) -> str | None:
    """The `## ` section whose heading line matches `heading`, up to the next `## ` heading."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"##\s", l) and re.search(heading, l, re.I)), None)
    if start is None:
        return None
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"##\s", lines[j])), len(lines))
    return "\n".join(lines[start:end])


def table_rows(text: str, first_cell: str) -> list[str]:
    """The table rows whose first cell matches `first_cell`, flattened."""
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.lstrip().startswith("|") else []
        if cells and re.search(first_cell, cells[0]):
            out.append(flat(line))
    return out


def with_all(chunks: list[str], *patterns: str) -> list[str]:
    """The chunks matching every pattern (case-insensitive)."""
    return [c for c in chunks if all(re.search(p, c, re.I) for p in patterns)]


def in_order(chunk: str, *patterns: str) -> bool:
    """Each pattern matches after the previous one's match."""
    pos = 0
    for p in patterns:
        m = re.compile(p, re.I).search(chunk, pos)
        if not m:
            return False
        pos = m.end()
    return True


def missing(text: str, checks: dict) -> list[str]:
    """The names of the checks `text` fails; a check is a regex (case-insensitive) or a predicate."""
    return [name for name, check in checks.items()
            if not (check(text) if callable(check) else re.search(check, text, re.I))]


def cmd(name: str) -> str:
    """A slash command as a whole name: `/code-review` but not `/mattpocock-skills:code-review`."""
    return rf"(?<![\w/:.-]){re.escape(name)}(?![\w-])"


def short(s: str, n: int = 240) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


# --- the words the criteria turn on --------------------------------------------------------------

POCOCK = cmd("/mattpocock-skills:code-review")
BUILTIN = cmd("/code-review")
CHECK_CMD = cmd("/harness:check")
WRAP_CMD = cmd("/harness:wrap")
REVIEW_CMDS = re.compile(f"{POCOCK}|{BUILTIN}")
CS = r"CODING_STANDARDS"
JUDGEMENT = r"\bjudge?ments?(?:\s+calls?)?\b"

# #13: "a change that touches security, migrations, parsers, invariants or anything expensive if wrong"
RISKS = {
    "security": r"\bsecur",
    "migrations": r"\bmigrat",
    "parsers": r"\bpars(?:er|ing)",
    "invariants": r"\binvariant",
    "anything expensive if wrong": r"\bexpensive\b",
}

# the file's presence or absence, as a condition: "has a `CODING_STANDARDS.md`", "if
# `CODING_STANDARDS.md` exists", "without a `CODING_STANDARDS.md`"; and, once the file is named in the
# block, "when it has none", "if there is one", "where it exists"
HAS_FILE = (rf"\b(?:has|have|had|keeps?|carries|contains?)\b[^,;]{{0,30}}{CS}"
            rf"|{CS}\S*\s+(?:file\s+)?(?:exists?|is present|is there|is absent|is missing|does(?: not|n't) exist)"
            rf"|\b(?:no|without)\b[^,;]{{0,12}}{CS}")
HAS_IT = (r"\b(?:has|have)\s+(?:none|no such file|one|it)\b|\bthere(?:'s| is| isn't| is no)\b"
          r"|\bit (?:exists|does(?: not|n't) exist)\b|\b(?:it is|it's) (?:present|absent|missing)\b")
CONDITION = r"\b(?:when|if|where|unless|once|while)\b"


def review_conditions(block: str) -> list[str]:
    """The review commands in `block` (`/mattpocock-skills:code-review`, the built-in `/code-review`)
    that are conditioned on whether `CODING_STANDARDS.md` exists: the condition stands before the
    command in its sentence (back to the previous review command), or right after it, before the
    next comma ("`/mattpocock-skills:code-review <review base>` when the repository has a …")."""
    exists = HAS_FILE + (f"|{HAS_IT}" if CS in block else "")
    before_rx = re.compile(rf"{CONDITION}[^,;]*?(?:{exists})", re.I)
    after_rx = re.compile(rf"`?\s*(?:<[^>]*>`?)?\s*(?:\w+\s+){{0,3}}?{CONDITION}[^,;]*?(?:{exists})", re.I)
    out = []
    for s in sentences(block):
        prev = 0
        for m in REVIEW_CMDS.finditer(s):
            before = s[prev:m.start()]
            after = re.split(rf"[,;]|{REVIEW_CMDS.pattern}", s[m.end():], maxsplit=1)[0]
            if before_rx.search(before) or after_rx.match(after):
                out.append(s)
            prev = m.end()
    return out


DECIDE = r"\b(?:decides?|chooses?|selects?|picks?|determines?|governs?|sets?)\b"
EXIST_WORD = r"\b(?:whether|presence|absence|existence|exists?)\b"
DENY = r"\bnot\b|n't\b|\bnever\b|\bno longer\b|\bnor\b"
# within one sentence: a dot ends it only before whitespace, so `CODING_STANDARDS.md` stays inside
IN_SENTENCE = r"(?:[^.;|]|\.(?=\S))"
CHOICE_BY = rf"\bchoice\b[^.;|]{{0,20}}\bby\b[^.;|]{{0,12}}{CS}|\bchosen by\b[^.;|]{{0,12}}{CS}"


def decides_review(sentence: str) -> bool:
    """The sentence says that whether `CODING_STANDARDS.md` exists decides the review: "whether it
    exists decides which review the flow runs", "the review depends on whether …", "the choice by
    `CODING_STANDARDS.md`". A denial between the two ("no longer decides") is not that."""
    if re.search(r"\bregardless\b|\bwhether or not\b|\bno matter\b", sentence, re.I):
        return False
    if re.search(CHOICE_BY, sentence, re.I):
        return True
    for m in re.finditer(EXIST_WORD, sentence, re.I):
        span = re.match(rf"{EXIST_WORD}{IN_SENTENCE}*?{DECIDE}{IN_SENTENCE}*?\breviews?\b", sentence[m.start():], re.I)
        if span and not re.search(DENY, span.group(0), re.I):
            return True
    for m in re.finditer(r"\breviews?\b", sentence, re.I):
        span = re.match(rf"\breviews?\b{IN_SENTENCE}*?\b(?:depends? on|is chosen by|is decided by|is picked by"
                        rf"|is selected by|turns on)\b{IN_SENTENCE}*?(?:{EXIST_WORD}|{CS})", sentence[m.start():], re.I)
        if span and not re.search(DENY, span.group(0), re.I):
            return True
    return False


# --- the same in Russian, for README.ru.md -------------------------------------------------------

RU_EXIST = r"(?:есть ли|наличи\w*|отсутстви\w*|существ\w*|\bесть\b|\bнет\b)"
RU_DECIDE = r"(?:зависит|выбира\w*|определя\w*|решает)"
RU_DENY = r"(?<!\w)(?:не|больше не|уже не|никогда)(?!\w)"
RU_CHOICE_BY = rf"\bвыбор\w*\s+(?:ревью\s+)?по\s+`?{CS}"


def ru_chooses_review(text: str) -> list[str]:
    """Sentences of Russian text that choose the review by whether `CODING_STANDARDS.md` exists: a
    review command conditioned on the file ("`/mattpocock-skills:code-review`, если в репозитории есть
    `CODING_STANDARDS.md`"), the file's existence deciding the review ("от того, есть ли он, зависит,
    какое ревью"), or "выбор по `CODING_STANDARDS.md`"."""
    out = []
    cond_after = re.compile(rf"`?\s*(?:<[^>]*>`?)?\s*,?\s*(?:если|когда|где)(?!\w)[^.;]{{0,50}}?(?<!\w)(?:есть|нет|существует|отсутствует)(?!\w)", re.I)
    cond_before = re.compile(rf"(?:если|когда|где)(?!\w)[^.;,]*?(?<!\w)(?:есть|нет)(?!\w)[^.;,]*?{CS}[^.;]*$", re.I)
    for s in sentences(text):
        if re.search(RU_CHOICE_BY, s, re.I):
            out.append(s)
            continue
        hit = False
        for m in REVIEW_CMDS.finditer(s):
            if cond_after.match(s[m.end():]) or cond_before.search(s[:m.start()]):
                hit = True
        for m in re.finditer(RU_EXIST, s, re.I):
            span = re.match(rf"{RU_EXIST}{IN_SENTENCE}*?{RU_DECIDE}{IN_SENTENCE}*?ревью", s[m.start():], re.I)
            if span and not re.search(RU_DENY, span.group(0), re.I):
                hit = True
        if hit:
            out.append(s)
    return out

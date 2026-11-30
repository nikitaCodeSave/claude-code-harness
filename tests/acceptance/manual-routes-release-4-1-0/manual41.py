"""Shared helpers for the acceptance tests of issue #12 (spec #10): the manual by routes, its bases in
the README, release 4.1.0.

The interfaces under test are the ones the ticket names: the manual a user opens, `docs/manual.md`
and `docs/manual.ru.md`; the README's *How we work — and why* and its twin *Как работать — и почему*,
and the README's line describing the manual; `AGENTS.md`; `CHANGELOG.md`'s `## [4.1.0]`; the other
acceptance tests, run as pytest runs them; and the three release commands. *A document a user reads*
is the two READMEs, the two manuals and what the plugin ships (the flow text, the commands, the setup
skill and its templates).

Expected values come from #12's criteria and its constraints from ADR 0004 (#13), ADR 0005 (#16), #11
and #15 — never from the texts as they stand, except where a criterion is about what the manual
holds at this commit: *every basis the manual dropped* is read off the manual these tests were
written on (`test_readme_agents.BASES`).

The manual's layout is the builder's within what #12 fixes. Its sections are its `## ` headings, each
recognised by what it is about (`KINDS`); a run of `## ` headings about routes counts as the one
routes section. A route is a `### ` heading inside the routes section with what follows it, or, when
the routes section has no `### ` heading, each of its `## ` headings. A route's sessions are its
numbered items — a numbered list item with what is nested under it, or a paragraph opening with a
bold number (`**1. …**`). Prose wraps, so text is matched one block at a time with whitespace
collapsed.
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLUGIN = REPO / "plugins" / "harness"
FLOW = PLUGIN / "hooks" / "flow.md"
SKILLS = PLUGIN / "skills"
TEMPLATES = SKILLS / "harness" / "templates"
MANUAL = {"en": REPO / "docs" / "manual.md", "ru": REPO / "docs" / "manual.ru.md"}
README = {"en": REPO / "README.md", "ru": REPO / "README.ru.md"}
BASES_HEADING = {"en": r"How we work — and why", "ru": r"Как работать — и почему"}
AGENTS = REPO / "AGENTS.md"
CHANGELOG = REPO / "CHANGELOG.md"
PLUGIN_JSON = PLUGIN / ".claude-plugin" / "plugin.json"
MARKET = REPO / ".claude-plugin" / "marketplace.json"
VERSION = "4.1.0"
LANGS = ("en", "ru")


def rel(path: Path) -> str:
    return str(path.relative_to(REPO))


def shipped() -> list[Path]:
    """The flow text, the commands, the setup skill and the templates."""
    return sorted({FLOW, *SKILLS.glob("*/SKILL.md"), *(p for p in TEMPLATES.rglob("*") if p.is_file())})


def flat(text: str) -> str:
    return " ".join(text.split())


def blocks(text: str) -> list[str]:
    """Top-level list items (with what is nested under them), paragraphs, fenced blocks, tables and
    headings, each flattened to one line."""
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
    """A block cut at sentence ends, at `;` and at table cell borders; a dot inside a name
    (`CLAUDE.md`) is not a sentence end."""
    return [s for s in re.split(r"(?<=[.!?])\s+|;\s*|\s*\|\s*", block) if s.strip()]


def with_all(chunks: list[str], *patterns: str) -> list[str]:
    return [c for c in chunks if all(re.search(p, c, re.I) for p in patterns)]


def in_order(chunk: str, *patterns: str) -> bool:
    pos = 0
    for p in patterns:
        m = re.compile(p, re.I).search(chunk, pos)
        if not m:
            return False
        pos = m.end()
    return True


def missing(text: str, checks: dict) -> list[str]:
    return [name for name, check in checks.items()
            if not (check(text) if callable(check) else re.search(check, text, re.I))]


def best(chunks: list[str], checks: dict) -> tuple[str | None, list[str]]:
    scored = sorted(((missing(c, checks), c) for c in chunks), key=lambda x: len(x[0]))
    return (scored[0][1], scored[0][0]) if scored else (None, list(checks))


def cmd(name: str) -> str:
    """A slash command as a whole name: `/code-review` but not `/mattpocock-skills:code-review`."""
    return rf"(?<![\w/:.-]){re.escape(name)}(?![\w-])"


def short(s: str, n: int = 300) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def section(text: str, heading: str) -> str | None:
    """The `## ` section whose heading line matches `heading`, up to the next `## ` heading."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"##\s", l) and re.search(heading, l, re.I)), None)
    if start is None:
        return None
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"##\s", lines[j])), len(lines))
    return "\n".join(lines[start:end])


def bases(lang: str) -> str:
    s = section(README[lang].read_text(), BASES_HEADING[lang])
    assert s, f"{README[lang].name} has no section {BASES_HEADING[lang]!r}"
    return s


def tables(text: str) -> list[list[list[str]]]:
    """Markdown tables as rows of cells, separator rows dropped."""
    out, cur = [], []
    for line in text.splitlines() + [""]:
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    return out


# --- the manual's sections -----------------------------------------------------------------------

ORDER = ["install", "every session", "routes", "Pocock skills", "between sessions", "don't", "link"]
KINDS = {
    "en": {
        "install": r"\binstall|\bset ?up\b|\bsetup\b",
        "every session": r"\bevery session\b|\beach session\b|/harness:start",
        "routes": r"\broutes?\b",
        "Pocock skills": r"\bpocock\b|\bmattpocock",
        "between sessions": r"\bbetween sessions\b",
        "don't": r"\bdon'?t\b|\bdo not\b",
        "link": r"\bwhy\b|\bbases?\b|\bcomes? from\b|\bgrounds\b|\breasons?\b",
    },
    "ru": {
        "install": r"установк|настройк",
        "every session": r"кажд\w*\s+сесси|/harness:start",
        "routes": r"маршрут",
        "Pocock skills": r"pocock|покок",
        "between sessions": r"между\s+сесси",
        "don't": r"не\s+делайте|чего\s+не\s+делать|нельзя",
        "link": r"почему|основани|откуда|обосновани",
    },
}


def h2(text: str) -> list[tuple[str, str]]:
    """The `## ` sections: (heading, the section's text from its heading to the next `## `)."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if re.match(r"##\s", l)]
    return [(lines[s], "\n".join(lines[s:e])) for s, e in zip(starts, starts[1:] + [len(lines)])]


def kind(heading: str, lang: str) -> str | None:
    return next((k for k in ORDER if re.search(KINDS[lang][k], heading, re.I)), None)


def kinds(lang: str) -> list[str | None]:
    """The manual's section kinds in order, a run of the same kind counted once."""
    out: list[str | None] = []
    for heading, _ in h2(MANUAL[lang].read_text()):
        k = kind(heading, lang)
        if not out or out[-1] != k or k is None:
            out.append(k)
    return out


def sections_of(lang: str, k: str) -> str:
    """The text of every `## ` section of kind `k`, in order."""
    return "\n".join(t for h, t in h2(MANUAL[lang].read_text()) if kind(h, lang) == k)


def routes(lang: str) -> list[tuple[str, str]]:
    """The routes: (heading, text), in order."""
    span = sections_of(lang, "routes")
    lines = span.splitlines()
    if any(re.match(r"###\s", l) for l in lines):
        starts = [i for i, l in enumerate(lines) if re.match(r"###\s", l)]
        ends = [next((j for j in range(s + 1, len(lines)) if re.match(r"#{2,3}\s", lines[j])), len(lines)) for s in starts]
        return [(lines[s], "\n".join(lines[s:e])) for s, e in zip(starts, ends)]
    return [(h, t) for h, t in h2(span)]


def sessions(route_text: str) -> list[str]:
    """A route's numbered items, each with what is nested under it."""
    return [b for b in blocks(route_text) if re.match(r"^(?:\d+[.)]|\*\*\d+[.)])\s", b)]


# --- words --------------------------------------------------------------------------------------

PR = {"en": r"\bpull requests?\b|\bPRs?\b", "ru": r"pull request|пулл?-?реквест|\bPR\b"}
MERGE = {"en": r"\bmerg", "ru": r"мерж|влива|влить|влейте|слива|слить|слейте|слияни|\bmerge"}
BRANCH = {"en": r"\bbranch", "ru": r"ветк"}
COMMIT = {"en": r"\bcommit", "ru": r"коммит"}
REVIEW = {"en": r"\breview|/mattpocock-skills:code-review|/harness:check", "ru": r"ревью|/mattpocock-skills:code-review|/harness:check"}
POCOCK_REVIEW = cmd("/mattpocock-skills:code-review")
CHECK_CMD = cmd("/harness:check")
WRAP_CMD = cmd("/harness:wrap")
CS = r"CODING_STANDARDS"

# #14, as #12's constraint from ADR 0005 states it: reproduce each, fix every real one in this change,
# reject the rest in one sentence each
FINDINGS = {
    "en": {
        "reproduce each finding": r"\breproduc",
        "fix every real one": r"\bfix\w*\s+(?:every|each|all)\b[^.;|]*?\breal\b|\bevery real\b",
        "in this change": r"\b(?:in|within) (?:this|the same) change\b",
        "reject the rest": r"\breject\w*\b[^.;|]*?\b(?:the )?(?:rest|others|remainder)\b",
        "in one sentence each": r"\bone sentence each\b|\ba sentence each\b",
    },
    "ru": {
        "воспроизвести каждую находку": r"воспроизв",
        "исправить каждую настоящую": r"(?:исправ\w*)[^.;|]*?(?:кажд\w*|все)\s+(?:\w+\s+)?(?:настоящ|реальн)\w*",
        "в этом изменении": r"в\s+(?:этом|том\s+же|этом\s+же)\s+изменени",
        "отклонить остальные": r"отклон\w*[^.;|]*?остальн\w*|остальн\w*[^.;|]*?отклон\w*",
        "по одному предложению": r"(?:одн\w+|по\s+одн\w+)\s+предложени",
    },
}

# #16's criterion, as #12's constraint from ADR 0005 states it for the manual
CRITERION = {
    "en": {
        "a substantive change": r"\bsubstantive\b|\bnon-trivial\b",
        "one that gets a review": r"\breview",
        "built on its own branch": r"\b(?:its|their) own branch\b|\bown branch\b|\bseparate branch\b",
        "committed before its review": r"\bcommit\w*\b[^.;]*?\bbefore\b[^.;]*?\breview",
        "arrives as a pull request": PR["en"],
        "a trivial change": r"(?<!non-)\btrivial\b",
        "committed to the main branch": r"\bcommit\w*\b[^.;]*?\b(?:main|default) branch\b",
        "without a review": r"\bwithout (?:a |any )?review\b|\bno review\b",
    },
    "ru": {
        "существенное изменение": r"существенн\w*|нетривиальн\w*",
        "которое проходит ревью": r"ревью",
        "строится в своей ветке": r"(?:сво|собственн|отдельн)\w*\s+ветк\w*",
        "коммитится до своего ревью": r"коммит\w*[^.;]*?(?:\bдо\b|\bперед\b)\s+(?:\w+\s+)?ревью",
        "приходит pull request'ом": PR["ru"],
        "тривиальное изменение": r"(?<!\w)тривиальн\w*",
        "коммитится в основную ветку": r"коммит\w*[^.;]*?(?:основн|главн)\w*\s+ветк\w*",
        "без ревью": r"без\s+ревью",
    },
}

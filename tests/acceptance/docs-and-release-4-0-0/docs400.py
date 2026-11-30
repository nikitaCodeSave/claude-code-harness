"""Shared helpers for the acceptance tests of issue #9 (spec #2): docs and release 4.0.0.

The interfaces under test are the ones the ticket names: the text people read (`README.md`,
`docs/manual.md` and their `.ru.md` twins, `CHANGELOG.md`), this repo's `AGENTS.md` and
`.claude/CLAUDE.md`, the plugin's description in `plugin.json` (and the marketplace entry that
repeats it), the repository as `grep` sees it, and the three release commands.

Expected values come from #9's criteria, the owner's two comments on #9, and #2 (Implementation
Decisions → Commands → start, and Docs and release; Out of Scope), never from the docs as they
stand. Wording is the builder's: prose wraps, so text is matched one unit at a time — a table row,
a list item with its continuation lines, a paragraph — with its whitespace collapsed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
VERSION = "4.0.0"

DOCS = ["README.md", "README.ru.md", "docs/manual.md", "docs/manual.ru.md"]
READMES = ["README.md", "README.ru.md"]
AGENTS = REPO / "AGENTS.md"
DEV_CLAUDE = REPO / ".claude" / "CLAUDE.md"
PLUGIN_JSON = REPO / "plugins" / "harness" / ".claude-plugin" / "plugin.json"
MARKET = REPO / ".claude-plugin" / "marketplace.json"
CHANGELOG = REPO / "CHANGELOG.md"

# The section #9 names, "the README's *How we work — and why*", and its twin in README.ru.md.
WHY = {"README.md": r"How we work — and why", "README.ru.md": r".*— и почему"}


def lang(doc: str) -> str:
    return "ru" if doc.endswith(".ru.md") else "en"


def read(doc: str) -> str:
    return (REPO / doc).read_text()


def flat(text: str) -> str:
    return " ".join(text.split())


def units(text: str) -> list[str]:
    """Table rows, list items (with their wrapped lines), headings and paragraphs, each flattened."""
    out: list[str] = []
    cur: list[str] = []
    fence = False

    def flush():
        if cur:
            out.append(flat(" ".join(cur)))
            cur.clear()

    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            flush()
            fence = not fence
            continue
        if fence:
            continue
        if not s:
            flush()
        elif s.startswith("|") or s.startswith("#"):
            flush()
            out.append(flat(s))
        else:
            if re.match(r"(?:[-*+]|\d+\.)\s", s):
                flush()
            cur.append(s)
    flush()
    return out


def sentences(unit: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+(?=[A-ZА-ЯЁ*`\"«(\[])", unit)


def section_span(text: str, heading: str) -> tuple[int, int] | None:
    """0-based [start, end) line range of the `## <heading>` section, or None."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.fullmatch(rf"##\s+{heading}\s*", l.strip())), None)
    if start is None:
        return None
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"##\s", lines[j])), len(lines))
    return start, end


def section(text: str, heading: str) -> str | None:
    span = section_span(text, heading)
    return None if span is None else "\n".join(text.splitlines()[span[0]:span[1]])


def why_section(doc: str) -> str | None:
    return section(read(doc), WHY[doc])


def changelog_entry(version: str = VERSION) -> str | None:
    """The `## [4.0.0]` entry of CHANGELOG.md, up to the next version heading."""
    text = CHANGELOG.read_text()
    m = re.search(rf"(?m)^##\s+\[?{re.escape(version)}\]?(?![\d.]).*$", text)
    if not m:
        return None
    nxt = re.search(r"(?m)^##\s+\[?\d+\.\d+\.\d+", text[m.end():])
    return text[m.start(): m.end() + (nxt.start() if nxt else len(text))]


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


def plugin_description() -> str:
    return json.loads(PLUGIN_JSON.read_text())["description"]


def marketplace_entry() -> dict:
    return next(p for p in json.loads(MARKET.read_text())["plugins"] if p["name"] == "harness")


def short(s: str, n: int = 160) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


# "no hooks": a negation whose list of things the kit does not ship includes hooks — "no hooks",
# "No agents, hooks or rulebooks", "No custom agents or hooks", "Ни агентов, ни хуков". A qualified
# noun ("no blocking hooks") or a single hook ("no hook text") is not the claim.
NO_HOOKS = {
    "en": re.compile(r"\b(?:no|without|nor)\s+(?:(?:custom|own)\s+)?"
                     r"(?:[\w-]+(?:,\s*|\s+(?:or|and|nor)\s+))*hooks\b", re.I),
    "ru": re.compile(r"(?<!\w)(?:ни|нет|без|никаких)\s+(?:(?:своих|собственных)\s+)?"
                     r"(?:[\w-]+(?:,\s*(?:ни\s+)?|\s+(?:и|или|ни)\s+))*хук(?:ов|и|ам)\b", re.I),
}

# A calendar cadence for the harness review (#2: §8 "review 'after a model upgrade' only").
CADENCE = {
    "en": re.compile(r"\bevery\s+(?:few|several|couple of|\d+(?:\s*[–-]\s*\d+)?)\s+(?:months?|weeks?|years?)\b"
                     r"|\b3\s*[–-]\s*6\s+months\b|\b(?:quarterly|twice a year|once a year)\b", re.I),
    "ru": re.compile(r"раз\s+в\s+(?:несколько\s+|пару\s+|\d+(?:\s*[–-]\s*\d+)?\s+)?месяц"
                     r"|кажды[ейх]\s+(?:несколько\s+|\d+(?:\s*[–-]\s*\d+)?\s+)месяц"
                     r"|\b3\s*[–-]\s*6\s+месяц|раз\s+в\s+(?:квартал|полгода|год)\b|ежеквартальн", re.I),
}
# #12 names the same moment "after a model change"; either wording is the moment, not a calendar.
UPGRADE = {
    "en": re.compile(r"\bafter a model (?:upgrade|change)\b", re.I),
    "ru": re.compile(r"после\s+(?:смены|обновления|апгрейда)\s+модели", re.I),
}
AUDIT_PHRASE = "audit my Claude Code harness"

RETIRED_ROUTES = re.compile(r"(?<![\w.-])/(?:mattpocock-skills:)?(?:retro|implement(?:-spec)?)(?![\w-])")

# The commands /harness:start routes to (#2, Implementation Decisions → Commands → start: the map
# and the on-ramps; the review and the operation needed twice from the route-by-what-you-found
# list). /harness:start itself is what the docs point to, so it is not counted.
MAP = {"/harness:task", "/harness:bugfix", "/harness:tests", "/harness:build", "/harness:check",
       "/harness:wrap", "/harness:skill", "/to-spec", "/to-tickets", "/wayfinder", "/grill-with-docs",
       "/research", "/improve-codebase-architecture"}
SLASH = re.compile(r"(?<![\w.-])/[a-z][\w-]*(?::[\w-]+)?")
NEXT = {"en": re.compile(r"\bnext\b", re.I), "ru": re.compile(r"следующ|дальше|далее", re.I)}

# #2 Out of Scope: "Surfaces other than the terminal (VS Code, desktop, Remote Control, Windows):
# not verified, marked so in the README."
SURFACES = {"VS Code": r"VS\s*Code", "desktop": r"desktop|десктоп|настольн", "Remote Control": r"Remote\s+Control",
            "Windows": r"Windows"}
TERMINAL = {"en": re.compile(r"\bterminal", re.I), "ru": re.compile(r"терминал", re.I)}
VERIFIED = {"en": re.compile(r"(?<!not )\bverified\b", re.I), "ru": re.compile(r"(?<!не )(?<!\w)проверен\w*", re.I)}
NOT_VERIFIED = {"en": re.compile(r"\bnot verified\b", re.I), "ru": re.compile(r"\bне\s+проверен\w*", re.I)}

HOOK_WORD = re.compile(r"\bhook|хук", re.I)


def frac(k: int, n: int) -> re.Pattern:
    """k/n as the docs write it: 7/9, 7 of 9, 7 out of 9, 7 из 9."""
    return re.compile(rf"(?<![\d.,]){k}\s*(?:/|out of|of|из)\s*{n}(?![\d.,]?\d)")

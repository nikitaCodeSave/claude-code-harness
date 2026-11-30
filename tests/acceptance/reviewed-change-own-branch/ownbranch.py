"""Shared helpers for the acceptance tests of issue #16 (ADR 0005, #14 built with it): a reviewed
change is built on its own branch, committed before its review, and arrives as a pull request.

The interfaces under test are the ones the ticket names. The *flow text* is
`plugins/harness/hooks/flow.md`. A *command* is read as the model reads it when it is typed: the body
of `plugins/harness/skills/<name>/SKILL.md`. *Kit text* is what the plugin ships: the flow text, every
`plugins/harness/skills/*/SKILL.md` and every file under the setup skill's `templates/`. The README is
read as a reader meets it, in English and in Russian: the section *How we work — and why* (*Как
работать — и почему*). The CHANGELOG is read above its `## [4.0.0]` heading — `## [Unreleased]`, or the
release that takes it in (#12 releases it as 4.1.0). The checks are run the way the ticket names
them: `./evals/run.sh mech` and `./evals/run.sh hook`.

Expected values come from #16's criteria and ADR 0005, never from the texts as they stand. Wording is
the builder's: prose wraps, and a rule may be a list item, a nested list or a paragraph, so text is
matched one block at a time — a top-level list item with what is nested under it, a paragraph, a
fenced block, a table — with its whitespace collapsed, and, where order or a single statement
matters, one sentence at a time.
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
README = REPO / "README.md"
README_RU = REPO / "README.ru.md"
CHANGELOG = REPO / "CHANGELOG.md"
WRAP_SCRIPT_PHRASE = re.compile(r"^\s*(PASS|FAIL) /harness:wrap: '(.+)'\s*$")


def command(name: str) -> Path:
    return SKILLS / name / "SKILL.md"


TASK, TESTS, BUGFIX, BUILD, START, WRAP, CHECK = (command(n) for n in
                                                    ("task", "tests", "bugfix", "build", "start", "wrap", "check"))


def commands() -> list[Path]:
    """Every user-invoked command the kit ships (the setup skill is not one)."""
    return sorted(p for p in SKILLS.glob("*/SKILL.md") if p.parent.name != "harness")


def kit_text() -> list[Path]:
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
    """A block cut at sentence ends and at `;`. A dot inside a name (`CLAUDE.md`, `.scratch/`) is not
    a sentence end: one is only a dot followed by whitespace. A colon does not cut: what follows it
    belongs to what precedes it."""
    return [s for s in re.split(r"(?<=[.!?])\s+|;\s*", block) if s.strip()]


def all_sentences(text: str) -> list[str]:
    return [s for b in blocks(text) for s in sentences(b)]


def section(text: str, heading: str) -> str | None:
    """The `## ` section whose heading line matches `heading`, up to the next `## ` heading."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"##\s", l) and re.search(heading, l, re.I)), None)
    if start is None:
        return None
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"##\s", lines[j])), len(lines))
    return "\n".join(lines[start:end])


def above_4_0_0() -> str:
    """CHANGELOG.md above its `## [4.0.0]` heading: `## [Unreleased]`, or the release that takes it in."""
    text = CHANGELOG.read_text()
    m = re.search(r"(?m)^##\s+\[?4\.0\.0\]?", text)
    assert m, "CHANGELOG.md has no 4.0.0 section to read above"
    first = re.search(r"(?m)^##\s", text)
    return text[first.start():m.start()] if first and first.start() < m.start() else ""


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


def best(chunks: list[str], checks: dict) -> tuple[str | None, list[str]]:
    """The chunk that fails the fewest checks, and what it fails."""
    scored = sorted(((missing(c, checks), c) for c in chunks), key=lambda x: len(x[0]))
    return (scored[0][1], scored[0][0]) if scored else (None, list(checks))


def cmd(name: str) -> str:
    """A slash command as a whole name: `/code-review` but not `/mattpocock-skills:code-review`."""
    return rf"(?<![\w/:.-]){re.escape(name)}(?![\w-])"


def short(s: str, n: int = 300) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


# --- the words the criteria turn on --------------------------------------------------------------

POCOCK = cmd("/mattpocock-skills:code-review")
CHECK_CMD = cmd("/harness:check")
WRAP_CMD = cmd("/harness:wrap")
MERGE_BASE = r"\bmerge-base\b|\bmerge base\b"
MAIN_BRANCH = r"\b(?:main|default) branch\b|`main`|\btrunk\b"
PR = r"\bpull requests?\b|\bPRs?\b|\bmerge requests?\b"
NEG = r"\bnot\b|n't\b|\bnever\b|\bno\b|\bnone\b|\bnothing\b|\bwithout\b"

# #13 / the flow text: "security, migrations, parsers, invariants or anything expensive if wrong"
RISKS = {
    "security": r"\bsecur",
    "migrations": r"\bmigrat",
    "parsers": r"\bpars(?:er|ing)",
    "invariants": r"\binvariant",
    "anything expensive if wrong": r"\bexpensive\b",
}

# --- #16's one criterion for a branch and a pull request ---------------------------------------

SUBSTANTIVE = r"\bsubstantive\b|\bnon-trivial\b"
TRIVIAL = r"(?<!non-)\btrivial\b"
OWN_BRANCH = r"\b(?:its|their) own branch\b|\bbranch of its own\b|\bown branch\b|\bseparate branch\b"
COMMITTED_BEFORE_REVIEW = (r"\bcommit\w*\b[^.;]*?\bbefore\b[^.;]*?\breview"
                           r"|\breview\w*\b[^.;]*?\bafter\b[^.;]*?\bcommit")
TO_MAIN = rf"\bcommit\w*\b[^.;]*?(?:{MAIN_BRANCH}|\bto main\b)"
WITHOUT_REVIEW = r"\bwithout (?:a |any |its )?review\b|\bno review\b|\bnot reviewed\b|\bunreviewed\b|\bskips? (?:the )?review"

CRITERION = {
    "a substantive change": SUBSTANTIVE,
    "one that gets a review": r"\breview",
    "built on its own branch": OWN_BRANCH,
    "committed before its review": COMMITTED_BEFORE_REVIEW,
    "arrives as a pull request": PR,
    "a trivial change": TRIVIAL,
    "committed to the main branch": TO_MAIN,
    "without a review": WITHOUT_REVIEW,
}

# a pull request tied to a spec: the criterion ADR 0005 replaces ("A change that went through a spec
# arrives as a pull request")
SPEC_PR = rf"\b(?:through|from|via|with) an? (?:spec|ticket)\b[^.;]*?(?:{PR})|(?:{PR})[^.;]*?\b(?:through|from|via) an? (?:spec|ticket)\b"

# --- #14: how review findings are handled ------------------------------------------------------

FINDINGS = {
    "reproduce each before changing anything":
        lambda t: bool(re.search(r"\breproduc\w*\b[^.;]*?\bbefore\b[^.;]*?\b(?:chang|fix|edit|touch)\w*\b", t, re.I)),
    "fix every real one": r"\bfix\w*\s+(?:every|each|all)\b[^.;]*?\breal\b",
    "in this change": r"\b(?:in|within) (?:this|the same) change\b",
    "none deferred to later work":
        lambda t: any(re.search(r"\bdefer", s, re.I) and re.search(NEG, s, re.I) for s in sentences(t)),
    "reject the rest": r"\breject\w*\b[^.;]*?\b(?:the )?(?:rest|others|remainder)\b",
    "in one sentence each": r"\bone sentence each\b|\ba sentence each\b|\bone sentence apiece\b",
}

# --- a command that creates a branch -----------------------------------------------------------

CREATES_BRANCH = (r"\b(?:creat\w*|cuts?|makes?)\b[^.;]{0,60}?\bbranch\b|\bbranch\b[^.;]{0,30}?\b(?:is |gets )?created\b"
                  r"|\bnew branch\b|\bgit (?:checkout|switch) -[bc]\b")
ON_MAIN = (r"\bon (?:the )?(?:main|default) branch\b|\bon `?main`?\b"
           r"|\b(?:if|when|while|whenever|once)\b[^.;]{0,40}?\b(?:main|default)\b")


def creation_sentences(text: str) -> list[str]:
    return [s for s in all_sentences(text) if re.search(CREATES_BRANCH, s, re.I)]


def position(sents: list[str], pattern: str, exclude: str | None = None) -> int | None:
    """The index of the first sentence matching `pattern` (and not `exclude`)."""
    return next((i for i, s in enumerate(sents)
                 if re.search(pattern, s, re.I) and not (exclude and re.search(exclude, s, re.I))), None)


NAMING = {
    "names it `<issue>-<slug>`": r"`?<issue>-<slug>`?",
    "`<feature>` for `.scratch/`": lambda t: any(re.search(r"<feature>", b) and ".scratch/" in b for b in blocks(t)),
    "uses a non-main branch already checked out as is":
        lambda t: any(re.search(r"\b(?:non-main|other|another|any other)\b[^.;]*?\bbranch\b"
                                r"|\bbranch\b[^.;]*?\b(?:other than|not|isn't) (?:the )?(?:main|default)\b", s, re.I)
                      and re.search(r"\bas is\b|\bas-is\b|\buses? (?:it|that one|that branch)\b|\bstays? on it\b"
                                    r"|\bkeeps? (?:it|that branch)\b|\bwork(?:s)? on it\b", s, re.I)
                      for s in all_sentences(t)),
    "defers to a branch convention the project's `CLAUDE.md` names":
        lambda t: any("CLAUDE.md" in s and re.search(r"\bconvention\b|\bnaming\b|\bscheme\b|\bpattern\b", s, re.I)
                      and re.search(r"\bbranch", s, re.I) for s in all_sentences(t)),
}

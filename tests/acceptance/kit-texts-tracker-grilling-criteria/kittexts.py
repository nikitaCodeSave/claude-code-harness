"""Shared helpers for the acceptance tests of issue #11 (spec #10): the kit's texts say specs live
only in the tracker; `/harness:start` recommends grilling and never requires it; `/harness:tests`
never invents acceptance criteria.

The interfaces under test are the ones the ticket names. *Shipped text* is, in #11's words, "the
flow text, the commands, the setup skill and the templates": `plugins/harness/hooks/flow.md`, every
`plugins/harness/skills/*/SKILL.md` and every file under `plugins/harness/skills/harness/templates/`.
A command is read as the model reads it when it is typed: its body; where a criterion is about the
prompt as a whole, its frontmatter too, since the description is what the `/` menu shows.

Expected values come from #11's criteria and from #10 (Implementation Decisions; user stories 1–12,
25 and 27), never from the texts as they stand. Wording is the builder's: prose wraps, and a rule may
be a list item, a nested list or a paragraph, so text is matched one block at a time — a top-level
list item with what is nested under it, a paragraph, a fenced block — with its whitespace collapsed,
and, where a block holds several rules, one sentence at a time.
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
TASK = SKILLS / "task" / "SKILL.md"
TESTS = SKILLS / "tests" / "SKILL.md"
WRAP = SKILLS / "wrap" / "SKILL.md"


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
    """Top-level list items (with what is nested under them), paragraphs and fenced blocks, each
    flattened to one line."""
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
    """A block cut at sentence ends and at `;`. A dot inside a name (`.scratch/`, `CLAUDE.md`) is
    not a sentence end: one is only a dot followed by whitespace."""
    return [s for s in re.split(r"(?<=[.!?])\s+|;\s*", block) if s.strip()]


def all_sentences(text: str) -> list[str]:
    return [s for b in blocks(text) for s in sentences(b)]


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


def cmd(name: str) -> str:
    """A slash command as a whole name: `/to-spec` but not `/to-specs`, `/x/to-spec` or `a/to-spec`."""
    return rf"(?<![\w/:.-]){re.escape(name)}(?![\w-])"


def section(text: str, heading: str) -> str | None:
    """The `## ` section whose heading matches `heading`, up to the next `## ` heading."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"##\s", l) and re.search(heading, l, re.I)), None)
    if start is None:
        return None
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"##\s", lines[j])), len(lines))
    return "\n".join(lines[start:end])


def short(s: str, n: int = 200) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


# --- the words the criteria turn on --------------------------------------------------------------

AGENT_SKILLS = r"Agent skills"
TRACKER = r"\btrackers?\b"
NEGATION = (r"\bno\b|\bnot\b|\bnone\b|\bwithout\b|\babsent\b|\bmissing\b|\blacks?\b|\blacking\b"
            r"|\bisn't\b|\bdoesn't\b|\bdoes not\b")
# "GitHub issues is the recommended tracker"
RECOMMENDED = r"\brecommend\w*|\bprefer\w*"
GITHUB_ISSUES = r"\bGitHub\b[^.;]{0,40}\bissues?\b|\bissues?\b[^.;]{0,20}\bGitHub\b"
# "a project with no remote that should not get one"
NO_REMOTE = r"\bno remote\b|\bwithout (?:a |any )?remote\b|\bno (?:git )?remotes?\b|\bremote-?less\b"
SHOULD_NOT_GET_ONE = (r"\bshould(?:n't| not)\b|\bmust(?:n't| not)\b|\bnot (?:meant|supposed|going|intended|to be)\b"
                      r"|\bnever\b|\bwon't\b|\bwill not\b|\bdo(?:es)?(?:n't| not) want\b"
                      r"|\bstays?\s+(?:local|offline|private|unpublished)\b|\bkeeps? (?:it )?(?:local|offline)\b")
# "the ask and its fixed interface cannot yet be stated in one message"
ONE_MESSAGE = r"\b(?:one|a single) message\b"
INTERFACE = r"\binterfaces?\b"
CANNOT_YET = r"\bcannot\b|\bcan't\b|\bcan not\b|\bnot yet\b|\bunable\b|\bis(?:n't| not) yet\b|\bnot (?:be )?stat"
ACCEPTANCE_CRITERIA = r"\bacceptance criteri(?:on|a)\b"
# the place a spec is a file in the repository
SPECS_DIR = r"(?<![\w.-])specs/"
SPEC_FILE = SPECS_DIR + r"|\bspecs?\b[^.;]{0,40}\bfiles?\b|\bfiles?\b[^.;]{0,20}\bspecs?\b"

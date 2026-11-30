"""#12, *Pocock skills table*, in English and in Russian.

- The table says, for each skill, who invokes it (the model or the user), where it sits on the routes
  and what it leaves behind.
- Model-invoked rows: `grilling`, `domain-modeling`, `diagnosing-bugs`, `prototype`, `research`,
  `code-review`, `codebase-design`, `pr`, `wizard`, `writing-for-agents`.
- Typed rows: `/grill-with-docs`, `/to-spec`, `/to-tickets`, `/wayfinder`, `/triage`,
  `/to-questionnaire`, `/handoff`, `/wait-what`, `/improve-codebase-architecture`,
  `/setup-matt-pocock-skills`.
- No table in the manual repeats the command map.

The table is in the manual's Pocock skills section; its columns are found by their headers. A row
belongs to a skill when its first cell names it (`code-review` also as
`/mattpocock-skills:code-review`, which keeps its full name). The command map is `/harness:start`'s:
situations mapped to the commands to type. A table repeats it when three or more of its rows start
from a situation — a first cell naming no command and no skill — and send the reader to commands
`/harness:start` routes to, three or more of them in all. A table keyed by skill or command, saying
where each sits, is not the map (#9 reads a list of the commands with what each does the same way)."""
import re

import pytest

from manual41 import LANGS, MANUAL, sections_of, tables

MODEL = ["grilling", "domain-modeling", "diagnosing-bugs", "prototype", "research", "code-review",
         "codebase-design", "pr", "wizard", "writing-for-agents"]
TYPED = ["/grill-with-docs", "/to-spec", "/to-tickets", "/wayfinder", "/triage", "/to-questionnaire", "/handoff",
         "/wait-what", "/improve-codebase-architecture", "/setup-matt-pocock-skills"]
HEADERS = {
    "en": {"who": r"\bwho\b|\binvok|\bcalled by\b|\btyped by\b", "where": r"\bwhere\b|\broutes?\b|\bwhen\b",
           "leaves": r"\bleaves?\b|\bleft\b|\boutputs?\b|\bresults?\b|\bproduces?\b|\bbehind\b"},
    "ru": {"who": r"кто|вызыва", "where": r"где|маршрут|когда",
           "leaves": r"оставля|остаётся|остается|результат|после\s+себя"},
}
BY_MODEL = {"en": r"\bmodel\b|\bClaude\b|\bagent\b|\bitself\b|\bautomatic", "ru": r"модел|Claude|агент|\bсам"}
BY_USER = {"en": r"\byou\b|\buser\b|\btyped?\b|\bowner\b", "ru": r"(?<!\w)вы(?!\w)|пользовател|ввод|набира|владел"}


def name_rx(name: str) -> str:
    bare = name.lstrip("/")
    prefix = r"(?:/?mattpocock-skills:)?" if bare == "code-review" else ""
    return rf"(?<![\w:-]){prefix}/?{re.escape(bare)}(?![\w-])"


def pocock_rows(lang):
    """(header, row) for each row of each table in the Pocock skills section."""
    text = sections_of(lang, "Pocock skills")
    assert text, f"{MANUAL[lang].name} has no Pocock skills section"
    ts = tables(text)
    assert ts, f"{MANUAL[lang].name}'s Pocock skills section has no table"
    return [(t[0], row) for t in ts for row in t[1:]]


def column(header, what, lang):
    return next((i for i, h in enumerate(header) if re.search(HEADERS[lang][what], h, re.I)), None)


@pytest.mark.parametrize("lang", LANGS)
def test_the_table_says_who_invokes_each_skill_where_it_sits_and_what_it_leaves(lang):
    rows = pocock_rows(lang)
    problems = []
    for header, row in rows:
        cols = {w: column(header, w, lang) for w in ("who", "where", "leaves")}
        absent = [w for w, i in cols.items() if i is None]
        if absent:
            problems.append(f"a table with header {header} has no column for {absent}")
            continue
        empty = [w for w, i in cols.items() if i >= len(row) or not row[i].strip(" -—–")]
        if empty:
            problems.append(f"row {row[0]}: empty {empty}")
        elif not re.search(BY_MODEL[lang] + "|" + BY_USER[lang], row[cols["who"]], re.I):
            problems.append(f"row {row[0]}: 'who' names neither the model nor the user: {row[cols['who']]}")
    assert not problems, f"{MANUAL[lang].name}'s Pocock skills table:\n  " + "\n  ".join(dict.fromkeys(problems))


def rows_for(lang, names, by):
    rows = pocock_rows(lang)
    out = {}
    for n in names:
        hit = [(h, r) for h, r in rows if re.search(name_rx(n), r[0].replace("`", ""), re.I)]
        if not hit:
            out[n] = "no row"
            continue
        who = [r[column(h, "who", lang)] for h, r in hit if column(h, "who", lang) is not None
               and column(h, "who", lang) < len(r)]
        if not any(re.search(by[lang], w, re.I) for w in who):
            out[n] = f"who: {who}"
    return out


@pytest.mark.parametrize("lang", LANGS)
def test_the_model_invoked_rows(lang):
    bad = rows_for(lang, MODEL, BY_MODEL)
    assert not bad, f"{MANUAL[lang].name}: model-invoked rows missing or not said to be the model's: {bad}"


@pytest.mark.parametrize("lang", LANGS)
def test_the_typed_rows(lang):
    bad = rows_for(lang, TYPED, BY_USER)
    assert not bad, f"{MANUAL[lang].name}: typed rows missing or not said to be the user's: {bad}"


# the commands /harness:start routes to (#9's list, which `docs-and-release-4-0-0` reads the same way)
MAP = {"/harness:task", "/harness:bugfix", "/harness:tests", "/harness:build", "/harness:check",
       "/harness:wrap", "/harness:skill", "/to-spec", "/to-tickets", "/wayfinder", "/grill-with-docs",
       "/research", "/improve-codebase-architecture"}
SLASH = re.compile(r"(?<![\w.-])/[a-z][\w-]*(?::[\w-]+)?")
SKILL_NAMES = re.compile("|".join(name_rx(n) for n in MODEL), re.I)


@pytest.mark.parametrize("lang", LANGS)
def test_no_table_repeats_the_command_map(lang):
    problems = []
    for t in tables(MANUAL[lang].read_text()):
        routing = [row for row in t[1:] if not SLASH.search(row[0]) and not SKILL_NAMES.search(row[0].replace("`", ""))
                   and any(c in MAP for cell in row[1:] for c in SLASH.findall(cell))]
        sent = sorted({c for row in routing for cell in row[1:] for c in SLASH.findall(cell) if c in MAP})
        if len(routing) >= 3 and len(sent) >= 3:
            problems.append(f"a table maps {len(routing)} situations to {sent}; header: {' | '.join(t[0])}")
    assert not problems, f"{MANUAL[lang].name}:\n  " + "\n  ".join(problems)

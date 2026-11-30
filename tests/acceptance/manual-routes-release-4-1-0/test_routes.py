"""#12, *Routes*, in English and in Russian.

- Each route is a numbered list of sessions, each saying what to type, what you see and what to check.
- The manual covers these routes: basic, which comes first; bigger than one session; large and still
  unclear (`/wayfinder`); bug; someone else's reports (`/triage`); the detours (`/research`,
  `/prototype`, `/to-questionnaire`); code health (`/improve-codebase-architecture`); an operation
  needed a second time (`/harness:skill`); a project carrying the old kit block (translation); after a
  model change (harness audit).
- The basic route goes: `/grill-with-docs` when the ask and its fixed interface cannot yet be stated
  in one message → `/harness:task` in the same session, which builds on the change's own branch and
  commits → one review, every real finding fixed in this change → `/harness:wrap`, which opens the pull
  request; the owner merges it.
- The route bigger than one session goes: `/grill-with-docs` → `/to-spec` → `/to-tickets`, then for
  each ticket `/harness:tests` in its own session, which creates the ticket's branch, and
  `/harness:build` in a fresh one on that branch → one review → `/harness:wrap`, which opens the
  ticket's pull request; merging it closes the ticket.

Each route is told apart by what it names (`SIGNATURES`), and the ten are matched to ten different
routes. The detours may be one route or three. Translation and the harness audit are started by a
phrase the user says, which stays in English in the Russian manual."""
import re

import pytest

from manual41 import (BRANCH, COMMIT, LANGS, MANUAL, MERGE, PR, REVIEW, cmd, in_order, missing, routes, sessions,
                      short)

TYPE = {"en": r"\btype\b|\bsay\b|\benter\b|`/[\w:-]+|^>", "ru": r"введите|наберите|скажите|напишите|`/[\w:-]+"}
SEE = {"en": r"\byou(?:'ll)? (?:see|get|receive)\b|\bsee\b|\bappears?\b|\bshows? you\b|\bprints?\b|\bcomes back\b"
             r"|\blands?\b|\breports?\b|\banswers?\b|\breplies\b",
       "ru": r"увидите|видите|появ\w*|покаж\w*|выведет|ответит|вернёт|получите|отчита\w*|сообщит"}
CHECK = {"en": r"(?<![:/\w-])check\b|\bverify\b|\bmake sure\b|\bconfirm\b|\blook (?:for|at)\b|\bensure\b",
         "ru": r"провер\w*|убедитесь|посмотрите|подтверд\w*"}


@pytest.mark.parametrize("lang", LANGS)
def test_each_route_is_a_numbered_list_of_sessions_saying_type_see_check(lang):
    rs = routes(lang)
    assert rs, f"{MANUAL[lang].name} has no routes"
    problems = []
    for heading, text in rs:
        items = sessions(text)
        if not items:
            problems.append(f"{heading}: no numbered list of sessions")
            continue
        for i, s in enumerate(items, 1):
            gaps = missing(s, {"what to type": TYPE[lang], "what you see": SEE[lang], "what to check": CHECK[lang]})
            if gaps:
                problems.append(f"{heading}, session {i}: lacks {gaps}: {short(s, 160)}")
    assert not problems, f"{MANUAL[lang].name}:\n  " + "\n  ".join(problems)


def has(*names):
    return lambda t: all(re.search(cmd(n), t) for n in names)


SIGNATURES = {
    "basic": None,  # the first route; checked by its own test below
    "bigger than one session": has("/to-spec", "/to-tickets", "/harness:tests", "/harness:build"),
    "large and still unclear (/wayfinder)": has("/wayfinder"),
    "bug": has("/harness:bugfix"),
    "someone else's reports (/triage)": has("/triage"),
    "the detours": lambda t: any(re.search(cmd(n), t) for n in ("/research", "/prototype", "/to-questionnaire")),
    "code health": has("/improve-codebase-architecture"),
    "an operation needed a second time": has("/harness:skill"),
    "the old kit block (translation)":
        lambda t: bool(re.search(r"move this project's harness onto the current kit|\btranslat|перев[оеё]д", t, re.I)),
    "after a model change (harness audit)": lambda t: "audit my Claude Code harness" in t,
}


def assign(cands: dict[str, list[int]]) -> dict[str, int] | None:
    """Ten routes to ten different routes of the manual, if possible."""
    names = sorted(cands, key=lambda n: len(cands[n]))
    taken: dict[int, str] = {}

    def go(i):
        if i == len(names):
            return True
        for r in cands[names[i]]:
            if r not in taken:
                taken[r] = names[i]
                if go(i + 1):
                    return True
                del taken[r]
        return False

    return {n: r for r, n in taken.items()} if go(0) else None


@pytest.mark.parametrize("lang", LANGS)
def test_the_manual_covers_the_routes(lang):
    rs = routes(lang)
    assert rs, f"{MANUAL[lang].name} has no routes"
    texts = [" ".join(t.split()) for _, t in rs]
    cands = {n: ([0] if n == "basic" else [i for i, t in enumerate(texts) if f(t)]) for n, f in SIGNATURES.items()}
    absent = [n for n, c in cands.items() if not c]
    assert not absent, f"{MANUAL[lang].name} has no route for: {absent}; its routes: {[h for h, _ in rs]}"
    detours = [n for n in ("/research", "/prototype", "/to-questionnaire") if not any(re.search(cmd(n), t) for t in texts)]
    assert not detours, f"{MANUAL[lang].name}'s routes do not name the detours {detours}"
    assert assign(cands), (f"{MANUAL[lang].name}: the ten routes do not each have a route of their own: "
                           f"{ {n: [rs[i][0] for i in c] for n, c in cands.items()} }")


BASIC = {
    "en": {
        "/grill-with-docs → /harness:task → review → /harness:wrap":
            lambda t: in_order(t, cmd("/grill-with-docs"), cmd("/harness:task"), REVIEW["en"], cmd("/harness:wrap")),
        "grilling when the ask cannot yet be stated in one message": r"\bone message\b",
        "/harness:task in the same session": r"\bsame session\b",
        "builds on the change's own branch": BRANCH["en"],
        "and commits": COMMIT["en"],
        "one review": r"\bone review\b",
        "every real finding fixed in this change":
            lambda t: bool(re.search(r"\bevery real\b|\bfix\w*\s+(?:every|each|all)\b[^.;]*?\breal\b", t, re.I))
            and bool(re.search(r"\b(?:in|within) (?:this|the same) change\b", t, re.I)),
        "/harness:wrap opens the pull request": lambda t: in_order(t, cmd("/harness:wrap"), PR["en"]),
        "the owner merges it": MERGE["en"],
    },
    "ru": {
        "/grill-with-docs → /harness:task → ревью → /harness:wrap":
            lambda t: in_order(t, cmd("/grill-with-docs"), cmd("/harness:task"), REVIEW["ru"], cmd("/harness:wrap")),
        "грилинг, когда запрос нельзя изложить одним сообщением": r"одн\w+\s+сообщени",
        "/harness:task в той же сессии": r"т(?:ой|у)\s+же\s+сесси|этой\s+же\s+сесси",
        "собирает в своей ветке изменения": BRANCH["ru"],
        "и коммитит": COMMIT["ru"],
        "одно ревью": r"одно\s+ревью|одного\s+ревью",
        "каждая настоящая находка исправлена в этом изменении":
            lambda t: bool(re.search(r"(?:кажд\w*|все)\s+(?:\w+\s+)?(?:настоящ|реальн)\w*", t, re.I))
            and bool(re.search(r"в\s+(?:этом|том\s+же|этом\s+же)\s+изменени", t, re.I)),
        "/harness:wrap открывает pull request": lambda t: in_order(t, cmd("/harness:wrap"), PR["ru"]),
        "владелец его вливает": MERGE["ru"],
    },
}


@pytest.mark.parametrize("lang", LANGS)
def test_the_basic_route_comes_first_and_goes_as_12_says(lang):
    rs = routes(lang)
    assert rs, f"{MANUAL[lang].name} has no routes"
    heading, text = rs[0]
    gaps = missing(" ".join(text.split()), BASIC[lang])
    assert not gaps, f"{MANUAL[lang].name}: the first route ({heading}) lacks: {gaps}"


BIGGER = {
    "en": {
        "/grill-with-docs → /to-spec → /to-tickets → /harness:tests → /harness:build → review → /harness:wrap":
            lambda t: in_order(t, *map(cmd, ("/grill-with-docs", "/to-spec", "/to-tickets", "/harness:tests",
                                             "/harness:build")), REVIEW["en"], cmd("/harness:wrap")),
        "for each ticket": r"\beach ticket\b|\bper ticket\b|\bevery ticket\b",
        "/harness:tests in its own session": r"\bown session\b|\bseparate session\b",
        "which creates the ticket's branch":
            lambda t: in_order(t, cmd("/harness:tests"), r"\bcreat\w*\b[^.;]{0,60}?\bbranch|\bbranch\b[^.;]{0,30}?\bcreated\b"),
        "/harness:build in a fresh one": r"\bfresh\b",
        "on that branch": lambda t: in_order(t, cmd("/harness:build"), BRANCH["en"]),
        "/harness:wrap opens the ticket's pull request": lambda t: in_order(t, cmd("/harness:wrap"), PR["en"]),
        "merging it closes the ticket":
            r"\bmerg\w*\b[^.;]*?\bclos\w*\b[^.;]*?\btickets?\b|\btickets?\b[^.;]*?\bclos\w*\b[^.;]*?\bmerg",
    },
    "ru": {
        "/grill-with-docs → /to-spec → /to-tickets → /harness:tests → /harness:build → ревью → /harness:wrap":
            lambda t: in_order(t, *map(cmd, ("/grill-with-docs", "/to-spec", "/to-tickets", "/harness:tests",
                                             "/harness:build")), REVIEW["ru"], cmd("/harness:wrap")),
        "для каждого тикета": r"кажд\w+\s+тикет|на\s+тикет",
        "/harness:tests в своей сессии": r"(?:сво|отдельн)\w*\s+сесси",
        "который создаёт ветку тикета": lambda t: in_order(t, cmd("/harness:tests"), r"созда\w*[^.;]{0,60}?ветк"),
        "/harness:build в свежей": r"свеж\w+",
        "в этой ветке": lambda t: in_order(t, cmd("/harness:build"), BRANCH["ru"]),
        "/harness:wrap открывает pull request тикета": lambda t: in_order(t, cmd("/harness:wrap"), PR["ru"]),
        "вливание закрывает тикет":
            rf"(?:{MERGE['ru']})\w*[^.;]*?закр\w*[^.;]*?тикет|тикет\w*[^.;]*?закр\w*[^.;]*?(?:{MERGE['ru']})",
    },
}


@pytest.mark.parametrize("lang", LANGS)
def test_the_route_bigger_than_one_session_goes_as_12_says(lang):
    rs = routes(lang)
    found = [(h, " ".join(t.split())) for h, t in rs if SIGNATURES["bigger than one session"](" ".join(t.split()))]
    assert found, f"{MANUAL[lang].name} has no route bigger than one session"
    gaps = min((missing(t, BIGGER[lang]) for _, t in found), key=len)
    assert not gaps, f"{MANUAL[lang].name}: the route bigger than one session lacks: {gaps}"

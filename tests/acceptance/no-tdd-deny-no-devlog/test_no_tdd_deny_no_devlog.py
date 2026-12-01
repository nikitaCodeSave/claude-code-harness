"""#21: no deny for a skill of `mattpocock-skills`, and the devlog's leftovers gone.

Each test checks a decision from the ticket, not a phrasing. `HARNESS_KIT` points the suite at
another checkout, so it can be run against the repository before #21 and seen failing. M7 still
failing on a planted date is shown once, in the build, not kept here.
"""
import os
import re
import subprocess
from pathlib import Path

KIT = Path(os.environ.get("HARNESS_KIT") or Path(__file__).resolve().parents[3])
SUITE = "tests/acceptance/no-tdd-deny-no-devlog"
READMES = {"en": ("README.md", "## How we work — and why"), "ru": ("README.ru.md", "## Как работать — и почему")}
USER_DOCS = ["README.md", "README.ru.md", "docs/manual.md", "docs/manual.ru.md"]

DENY_RULE = re.compile(r"Skill\(mattpocock-skills:tdd\)")
DENY_TDD = re.compile(r"\bdeny\w*\b[^.\n]{0,40}/tdd|/tdd`?\*{0,2} is denied|\bdenying `?/tdd"
                      r"|запрет\w*[^.\n]{0,40}/tdd|/tdd[^.\n]{0,40}запрещ", re.I)


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(KIT), *args], capture_output=True, text=True, check=False).stdout


def shipped_and_user_docs() -> list[Path]:
    shipped = [p for p in (KIT / "plugins" / "harness").rglob("*") if p.is_file()]
    return shipped + [KIT / d for d in USER_DOCS]


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    nxt = text.find("\n## ", start + len(heading))
    return text[start:] if nxt < 0 else text[start:nxt]


# Decision 1: no deny for a skill of mattpocock-skills
def test_no_shipped_text_or_user_doc_denies_tdd():
    hits = []
    for path in shipped_and_user_docs():
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            if DENY_RULE.search(line) or DENY_TDD.search(line):
                hits.append(f"{path.relative_to(KIT)}:{n}: {line.strip()[:140]}")
    assert not hits, "the kit still tells the reader to deny /tdd:\n  " + "\n  ".join(hits)


def test_the_readme_keeps_its_test_first_bases():
    for name, heading in READMES.values():
        bases = section((KIT / name).read_text(), heading)
        assert "/tdd" in bases, f"{name}'s *{heading[3:]}* lost the measured /tdd pipeline it rests on"


def test_the_changelog_tells_a_consumer_the_deny_is_theirs_to_remove():
    text = (KIT / "CHANGELOG.md").read_text()
    newest = re.split(r"(?m)^## \[", text)[1]
    assert re.search(r"/tdd|mattpocock-skills:tdd", newest), "the newest release does not record the /tdd deny going"
    assert re.search(r"\buser settings\b", newest) and re.search(r"\bremove", newest, re.I), \
        "the newest release does not tell a consumer that the deny in their user settings is theirs to remove"


# Decision 2: the devlog journal and the rules kept only for it
def test_the_devlog_journal_is_not_tracked():
    tracked = git("ls-files", ".claude/devlog").split()
    assert not tracked, f"{len(tracked)} file(s) of .claude/devlog/ are still tracked"


def test_no_live_dev_harness_file_names_the_devlog():
    hits = git("grep", "-n", "-i", "devlog", "--", "AGENTS.md", ".claude", ".gitignore", "tests", "evals/mech",
               ":!.claude/audits", ":!.claude/devlog", f":!{SUITE}").splitlines()
    assert not hits, "the dev harness still names the devlog:\n  " + "\n  ".join(h[:160] for h in hits)

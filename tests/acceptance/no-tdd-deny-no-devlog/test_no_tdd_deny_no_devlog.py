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
MANUALS = ["docs/manual.md", "docs/manual.ru.md"]

# A deny of the skill in any form: the permission rule, under its full or its short name.
DENY_RULE = re.compile(r"Skill\((?:mattpocock-skills:)?tdd\)")


def git(*args: str) -> str:
    proc = subprocess.run(["git", "-C", str(KIT), *args], capture_output=True, text=True)
    assert proc.returncode in (0, 1), f"git {' '.join(args)} failed: {proc.stderr.strip()}"  # 1: git grep found nothing
    return proc.stdout


def hits(path: Path, pattern: str) -> list[str]:
    return [f"{path.relative_to(KIT)}:{n}: {line.strip()[:140]}"
            for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1) if re.search(pattern, line)]


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    nxt = text.find("\n## ", start + len(heading.lstrip("\n")) + 1)
    return text[start:] if nxt < 0 else text[start:nxt]


# Decision 1: no deny for a skill of mattpocock-skills. Shipped text and the manual have no other
# reason to name /tdd, so they name it nowhere; the README names it only in its record of bases.
def test_no_shipped_text_or_user_doc_denies_tdd():
    found = []
    for path in [p for p in (KIT / "plugins" / "harness").rglob("*") if p.is_file()] + [KIT / m for m in MANUALS]:
        found += hits(path, r"/tdd\b|" + DENY_RULE.pattern)
    for name, heading in READMES.values():
        text = (KIT / name).read_text()
        outside = text.replace(section(text, heading), "")
        found += [f"{name}: {line.strip()[:140]}" for line in outside.splitlines()
                  if re.search(r"/tdd\b|" + DENY_RULE.pattern, line)]
    assert not found, "the kit still names /tdd outside the README's bases, or gives its deny:\n  " + "\n  ".join(found)


def test_the_readme_keeps_its_test_first_bases():
    for name, heading in READMES.values():
        bases = section((KIT / name).read_text(), heading)
        assert "/tdd" in bases, f"{name}'s *{heading[3:]}* lost the measured /tdd pipeline it rests on"


def test_the_changelog_tells_a_consumer_the_deny_is_theirs_to_remove():
    text = (KIT / "CHANGELOG.md").read_text()
    assert "\n## [4.2.2]" in text, "CHANGELOG.md has no 4.2.2 release"
    release = section(text, "\n## [4.2.2]")
    assert re.search(r"/tdd|mattpocock-skills:tdd", release), "4.2.2 does not record the /tdd deny going"
    assert re.search(r"\buser settings\b", release) and re.search(r"\bremove", release, re.I), \
        "4.2.2 does not tell a consumer that the deny in their user settings is theirs to remove"


# Decision 2: the devlog journal and the rules kept only for it
def test_the_devlog_journal_is_not_tracked():
    tracked = git("ls-files", ".claude/devlog").split()
    assert not tracked, f"{len(tracked)} file(s) of .claude/devlog/ are still tracked"


def test_no_live_dev_harness_file_names_the_devlog():
    hits = git("grep", "-n", "-i", "devlog", "--", "AGENTS.md", ".claude", ".gitignore", "tests", "evals/mech",
               ":!.claude/audits", ":!.claude/devlog", f":!{SUITE}").splitlines()
    assert not hits, "the dev harness still names the devlog:\n  " + "\n  ".join(h[:160] for h in hits)

"""#9, criterion 6: `grep -rn` for `no hooks`, `trajectory`, `3–6 months`, `/retro`, `/implement`,
`specs/<slug>` across the repo: every hit fixed or noted as legitimately different.

"Across the repo" is every file git tracks or would track (`git grep --untracked`: `.git/` and
ignored caches are not the repo). Each hit is read one match at a time; a line passes only when
every match on it is in a class that is legitimately different, and each class is named with its
basis:
- `.claude/devlog/`, `.claude/audits/`: frozen provenance — `AGENTS.md`: never edit;
- `CHANGELOG.md`: the record of what each release changed, retired mechanisms included (criterion
  4 needs the 4.0.0 entry to name `trajectory`'s removal);
- `tests/`: acceptance tests that assert these are gone;
- `evals/fixtures/old-kit-block.md`, `evals/fixtures/kit3-tally/`: the 3.x block reproduced on
  purpose, for translation and the hook's gating to be checked against;
- `evals/results/`: the verbatim output of earlier session runs;
- `docs/adr/`: the decision record — an ADR keeps the decision it supersedes, with its context
  (#10, user story 25: a grep for `specs/` finds only history);
- `trajectory` as the word for a session's path, which `/harness:skill` works from — not the
  retired command (`/harness:trajectory`, `harness:trajectory`, `skills/trajectory`, `` `trajectory` ``);
- `/retro` or `/implement` inside the README's *How we work — and why* or its twin: the record of
  bases, where a tool is cited as a source, not routed to.
`specs/<slug>.md` in `/harness:task` is not among them: ADR 0003 puts its spec in the tracker
(#11, "Acceptance tests that pinned the old `specs/` exception go or change with it").
Any other hit is one the build has to fix; a hit it judges legitimately different outside these
classes is the owner's call, since these tests are read-only for the build."""
import re
import subprocess

from docs400 import REPO, WHY, section_span, short

PATTERN = r"no hooks|trajectory|3–6 months|/retro|/implement|specs/<slug>"
COMMAND_NAME = re.compile(r"(?:/?harness:|skills/)trajectory\b|`trajectory`")
WHOLE_FILE = {
    ".claude/devlog/": "frozen provenance",
    ".claude/audits/": "frozen provenance",
    "CHANGELOG.md": "the release record",
    "tests/": "acceptance tests asserting removal",
    "evals/fixtures/old-kit-block.md": "the 3.x block reproduced on purpose",
    "evals/fixtures/kit3-tally/": "the 3.x block reproduced on purpose",
    "evals/results/": "output of earlier session runs",
    "docs/adr/": "the decision record",
}


def why_spans():
    out = {}
    for doc, heading in WHY.items():
        span = section_span((REPO / doc).read_text(), heading)
        if span:
            out[doc] = span
    return out


def legit(path, lineno, line, m, spans):
    if any(path == p or (p.endswith("/") and path.startswith(p)) for p in WHOLE_FILE):
        return True
    word = m.group(0)
    if word == "trajectory":
        return not any(c.start() <= m.start() < c.end() for c in COMMAND_NAME.finditer(line))
    if word in ("/retro", "/implement") and path in spans:
        start, end = spans[path]
        return start <= lineno - 1 < end
    return False


def test_every_hit_is_fixed_or_legitimately_different():
    p = subprocess.run(["git", "-C", str(REPO), "grep", "--untracked", "-n", "-I", "-E", PATTERN],
                       capture_output=True, text=True)
    assert p.returncode in (0, 1), f"git grep failed: {p.stderr}"
    spans = why_spans()
    left = []
    for hit in p.stdout.splitlines():
        path, lineno, line = hit.split(":", 2)
        bad = [m.group(0) for m in re.finditer(PATTERN, line) if not legit(path, int(lineno), line, m, spans)]
        if bad:
            left.append(f"{path}:{lineno}: {sorted(set(bad))}: {short(line.strip(), 140)}")
    assert not left, f"{len(left)} hit(s) neither fixed nor legitimately different:\n  " + "\n  ".join(left)

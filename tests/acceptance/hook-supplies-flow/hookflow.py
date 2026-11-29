"""Shared helpers for the acceptance tests of issue #3 (spec #2).

The seam under test is the one Claude Code itself uses: the single `SessionStart` command hook
that `plugins/harness/hooks/hooks.json` declares. A directory goes in (as the process cwd, the
`cwd` field of the stdin payload and `CLAUDE_PROJECT_DIR`), the hook's stdout comes out. Nothing
here knows how the hook is implemented.

The marker (chosen by the owner for #3): a line that is exactly `<!-- harness -->` in a
`CLAUDE.md`, searched from the starting directory upwards to the repository root.

The old kit block (`fixtures/old-kit-block.md`) is a frozen copy of the *How we work* and
*Project knowledge* sections of the 3.x root template, taken verbatim at the commit these tests
were written on.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLUGIN = REPO / "plugins" / "harness"
MARKER = "<!-- harness -->"
OLD_BLOCK = (HERE / "fixtures" / "old-kit-block.md").read_text()
LIMIT = 10_000  # characters; beyond it Claude Code silently swaps the text for a short preview

PROJECT_TEXT = """\
A small order service: an HTTP API and a background worker. Done means `make test` exits 0.

## Commands

```bash
make test
```

## Boundaries

- **Ask first:** new dependencies.
"""


def git(path: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=acceptance", "-c", "user.email=acceptance@example.invalid", *args],
        cwd=path, check=True, capture_output=True,
    )


def claude_md(*, marker: bool, old_block: bool = False, extra: str = "") -> str:
    head = "# orders\n" + (MARKER + "\n" if marker else "") + "\n"
    return head + PROJECT_TEXT + extra + ("\n" + OLD_BLOCK if old_block else "")


def make_repo(path: Path, root_claude_md: str | None, components: dict[str, str] | None = None) -> Path:
    """A git repository with an optional root CLAUDE.md and component directories
    (relative path -> that component's CLAUDE.md text)."""
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q")
    if root_claude_md is not None:
        (path / "CLAUDE.md").write_text(root_claude_md)
    for rel, text in (components or {}).items():
        d = path / rel
        d.mkdir(parents=True, exist_ok=True)
        (d / "CLAUDE.md").write_text(text)
        (d / "README.md").write_text(f"{rel}\n")
    (path / "README.md").write_text("orders\n")
    git(path, "add", "-A")
    git(path, "commit", "-qm", "base")
    return path


def hooks_file(plugin_root: Path = PLUGIN) -> Path:
    return plugin_root / "hooks" / "hooks.json"


def session_start_hooks(plugin_root: Path = PLUGIN) -> list[tuple[dict, dict]]:
    """(matcher group, hook) pairs declared for SessionStart. Fails if no hooks file exists."""
    f = hooks_file(plugin_root)
    assert f.is_file(), f"{f} does not exist: the plugin declares no SessionStart hook"
    data = json.loads(f.read_text())
    groups = (data.get("hooks") or {}).get("SessionStart") or []
    return [(g, h) for g in groups for h in (g.get("hooks") or [])]


def the_hook(plugin_root: Path = PLUGIN) -> tuple[dict, dict]:
    """The single SessionStart command hook: (its matcher group, the hook)."""
    pairs = [(g, h) for g, h in session_start_hooks(plugin_root) if h.get("type") == "command"]
    assert len(pairs) == 1, f"expected exactly one SessionStart command hook, found {len(pairs)}"
    return pairs[0]


def declared_command(plugin_root: Path = PLUGIN) -> str:
    return the_hook(plugin_root)[1]["command"]


def run_hook(start: Path, *, plugin_root: Path = PLUGIN, source: str = "startup",
             session_id: str | None = None) -> subprocess.CompletedProcess:
    """Run the declared hook the way Claude Code does for a session started in `start`."""
    root = str(plugin_root)
    command = declared_command(plugin_root).replace("${CLAUDE_PLUGIN_ROOT}", root)
    sid = session_id or str(uuid.uuid4())
    payload = {
        "session_id": sid,
        "transcript_path": str(Path(tempfile.gettempdir()) / f"{sid}.jsonl"),
        "cwd": str(start),
        "hook_event_name": "SessionStart",
        "source": source,
    }
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
    env.update(CLAUDE_PLUGIN_ROOT=root, CLAUDE_PROJECT_DIR=str(start))
    return subprocess.run(["bash", "-c", command], input=json.dumps(payload).encode(), cwd=start,
                          env=env, capture_output=True, timeout=60)


def is_silent(proc: subprocess.CompletedProcess) -> bool:
    return proc.returncode == 0 and proc.stdout.strip() == b""


def supplied_text(proc: subprocess.CompletedProcess) -> str:
    """The flow text the hook supplied; fails with the hook's own output if it supplied none."""
    shown = f"exit {proc.returncode}, stdout {proc.stdout[:300]!r}, stderr {proc.stderr[:300]!r}"
    assert proc.returncode == 0, f"hook failed: {shown}"
    assert proc.stdout.strip(), f"hook supplied nothing: {shown}"
    try:
        out = json.loads(proc.stdout)
    except ValueError:
        raise AssertionError(f"hook stdout is not JSON: {shown}") from None
    text = ((out.get("hookSpecificOutput") or {}) if isinstance(out, dict) else {}).get("additionalContext")
    assert isinstance(text, str) and text.strip(), f"no hookSpecificOutput.additionalContext: {shown}"
    return text


def lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.strip()]


FIRST_PERSON = re.compile(r"(?<![\w/-])I(?![\w/-])|\b[Mm](?:e|y|yself)\b")

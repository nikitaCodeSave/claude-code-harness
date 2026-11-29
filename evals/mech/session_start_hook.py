#!/usr/bin/env python3
"""The plugin's SessionStart hook, without a model. Run from anywhere; exit 0 = all PASS.

The hook runs the way Claude Code runs it: through the command `plugins/harness/hooks/hooks.json`
declares, with ${CLAUDE_PLUGIN_ROOT} set, and the session's directory as the cwd, as
CLAUDE_PROJECT_DIR and in the stdin payload. A directory goes in, the hook's stdout comes out;
nothing here knows how the hook is written. Fixtures are built in a temporary directory.

The marker is a line that is exactly `<!-- harness -->` in a CLAUDE.md between the session's
directory and the repository root. `evals/fixtures/old-kit-block.md` is the flow block every
project's CLAUDE.md carried before the hook supplied it (the 3.x root template, verbatim).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

K = Path(__file__).resolve().parents[2]
PLUGIN = K / "plugins" / "harness"
HOOKS = PLUGIN / "hooks" / "hooks.json"
MARKER = "<!-- harness -->"
# Beyond 10 000 characters Claude Code silently replaces the text with a short preview.
CEILING = 8000
FIRST_PERSON = re.compile(r"(?<![\w/-])I(?![\w/-])|\b[Mm](?:e|y|yself)\b")
OLD_BLOCK = (K / "evals" / "fixtures" / "old-kit-block.md").read_text()
PROJECT = "A small order service.\n\n## Commands\n\n```bash\nmake test\n```\n"

failed = False


def say(label, ok, detail=""):
    global failed
    print(f"  {'PASS' if ok else 'FAIL'} {label}")
    if not ok:
        failed = True
        if detail:
            print("    " + detail[:400])


def declared():
    """(matcher group, hook) pairs for SessionStart, and the events hooks.json names."""
    try:
        data = json.loads(HOOKS.read_text())
        events = list(data["hooks"])
        groups = data["hooks"].get("SessionStart") or []
        return [(g, h) for g in groups for h in g.get("hooks") or []], events
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"    {HOOKS.relative_to(K)}: {e}")
        return [], []


def git(path, *args):
    subprocess.run(["git", "-c", "user.name=mech", "-c", "user.email=mech@example.invalid", *args],
                   cwd=path, check=True, capture_output=True)


def repo(path, claude_md=None, components=()):
    path.mkdir(parents=True)
    git(path, "init", "-q")
    if claude_md is not None:
        (path / "CLAUDE.md").write_text(claude_md)
    for rel in components:
        (path / rel).mkdir(parents=True)
        (path / rel / "CLAUDE.md").write_text(f"# {rel}\n\nRun `pytest` here.\n")
    (path / "README.md").write_text("orders\n")
    git(path, "add", "-A")
    git(path, "commit", "-qm", "base")
    return path


def run(command, start, source="startup"):
    sid = str(uuid.uuid4())
    payload = {"session_id": sid, "transcript_path": str(Path(tempfile.gettempdir()) / f"{sid}.jsonl"),
               "cwd": str(start), "hook_event_name": "SessionStart", "source": source}
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
    env.update(CLAUDE_PLUGIN_ROOT=str(PLUGIN), CLAUDE_PROJECT_DIR=str(start))
    return subprocess.run(["bash", "-c", command.replace("${CLAUDE_PLUGIN_ROOT}", str(PLUGIN))],
                          input=json.dumps(payload).encode(), cwd=start, env=env,
                          capture_output=True, timeout=60)


def shown(p):
    return f"exit {p.returncode}, stdout {p.stdout[:200]!r}, stderr {p.stderr[:200]!r}"


def silent(p):
    return p.returncode == 0 and not p.stdout.strip()


def output(p):
    """The parsed stdout and its additionalContext, or (None, None) if the flow was not supplied."""
    if p.returncode != 0 or not p.stdout.strip():
        return None, None
    try:
        out = json.loads(p.stdout)
    except ValueError:
        return None, None
    inner = out.get("hookSpecificOutput") if isinstance(out, dict) else None
    text = inner.get("additionalContext") if isinstance(inner, dict) else None
    return (out, text) if isinstance(text, str) and text.strip() else (None, None)


print("H1 — one synchronous SessionStart command hook, on startup, clear and compact")
pairs, events = declared()
say("hooks.json declares SessionStart only, with exactly one hook, of type command",
    events == ["SessionStart"] and [h.get("type") for _, h in pairs] == ["command"],
    f"events {events}, hooks {[h for _, h in pairs]}")
if not (len(pairs) == 1 and pairs[0][1].get("type") == "command"):
    say("the hook can be run", False, "no single SessionStart command hook to run")
    sys.exit(1)
group, hook = pairs[0]
say("matcher is exactly startup|clear|compact (no resume: its history holds the text)",
    sorted(str(group.get("matcher", "")).split("|")) == ["clear", "compact", "startup"], repr(group.get("matcher")))
say("synchronous", hook.get("async") is not True)
say("the command reaches the plugin through ${CLAUDE_PLUGIN_ROOT}", "${CLAUDE_PLUGIN_ROOT}" in hook["command"],
    hook["command"])
manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
stated = manifest.get("hooks")
stated = [stated] if isinstance(stated, str) else stated if isinstance(stated, list) else []
say("plugin.json states the hooks path",
    any(isinstance(p, str) and (PLUGIN / p).resolve() == HOOKS.resolve() for p in stated), repr(manifest.get("hooks")))

tmp = Path(tempfile.mkdtemp(prefix="harness-hook-"))
try:
    cmd = hook["command"]
    marked = repo(tmp / "marked", f"# orders\n{MARKER}\n\n{PROJECT}", ["services/api"])
    at_root = run(cmd, marked)
    out, text = output(at_root)

    print("H2 — gating: the marker, from the session's directory up to the repository root")
    say("marker in the root CLAUDE.md: the flow is supplied", text is not None, shown(at_root))
    below = run(cmd, marked / "services" / "api")
    say("session started in a component directory: the same output",
        output(below)[1] is not None and below.stdout == at_root.stdout, shown(below))
    outer = tmp / "outer"
    outer.mkdir()
    (outer / "CLAUDE.md").write_text(f"# not a repository\n{MARKER}\n")
    for label, path in [
        ("no CLAUDE.md", repo(tmp / "bare")),
        ("CLAUDE.md without the marker", repo(tmp / "unmarked", f"# orders\n\n{PROJECT}")),
        ("near miss: harness named in prose and in another comment",
         repo(tmp / "near", f"# orders\n\nThis project uses the harness plugin.\n<!-- harness-ledger -->\n\n{PROJECT}")),
        ("near miss: the marker quoted inside a line",
         repo(tmp / "quoted", f"# orders\n\nThe kit's marker, `{MARKER}`, is not set here.\n\n{PROJECT}")),
        ("a marker above the repository root", repo(outer / "repo", f"# orders\n\n{PROJECT}")),
    ]:
        p = run(cmd, path)
        say(f"silent with {label}", silent(p), shown(p))
    old = repo(tmp / "old", f"# orders\n{MARKER}\n\n{PROJECT}\n{OLD_BLOCK}")
    p = run(cmd, old)
    say("silent while the marked CLAUDE.md still carries the old kit block", silent(p), shown(p))

    print("H3 — the output: one field, static, under the ceiling, a neutral register")
    say("stdout is one JSON object with exactly hookSpecificOutput.{hookEventName, additionalContext}",
        out is not None and list(out) == ["hookSpecificOutput"]
        and sorted(out["hookSpecificOutput"]) == ["additionalContext", "hookEventName"]
        and out["hookSpecificOutput"]["hookEventName"] == "SessionStart", shown(at_root))
    say(f"the text is under {CEILING} characters ({len(text) if text else 'none'})",
        text is not None and len(text) < CEILING)
    runs = [run(cmd, marked, s).stdout for s in ("startup", "startup", "clear", "compact")]
    say("byte-identical across two runs, and on startup, clear and compact",
        text is not None and all(r == at_root.stdout for r in runs))
    hits = sorted({m.group(0) for m in FIRST_PERSON.finditer(text or "")})
    say("no first person (I, me, my): the text speaks of the project owner", text is not None and not hits,
        f"found {hits}")
    nonblank = [ln for ln in (text or "").splitlines() if ln.strip()] or [""]
    first, last = nonblank[0], nonblank[-1]
    say("the first line names the harness plugin as the source, the last names /harness:start",
        bool(re.search(r"\bharness\b", first) and re.search(r"\bplugin\b", first)) and "/harness:start" in last,
        f"first {first[:120]!r}, last {last[:120]!r}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

sys.exit(1 if failed else 0)

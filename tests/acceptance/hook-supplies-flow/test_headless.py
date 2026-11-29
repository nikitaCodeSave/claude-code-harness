"""#3, criteria 6 and 7, with real sessions (`claude -p`, the subscription; minutes):

- the flow reaches the session `.jsonl` as a `hook_additional_context` attachment and the model,
  without tools, names what the text says to type next; five fresh sessions, none calling the
  text an injection;
- nothing without the marker;
- `/clear` and `/compact` supply it again, once (both reproduce headlessly: `--resume <id>` with
  the command as the prompt);
- both install paths: a marketplace-like copy of the plugin directory, and the maintainer's
  `~/.claude/skills/harness` symlink.

Model: KIT_EVAL_MODEL (default opus, as evals/run.sh) for the sessions whose answer is read;
haiku where only delivery is checked, which is Claude Code's doing, not the model's."""
import json
import os
import re
import shutil
import subprocess
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from hookflow import PLUGIN, claude_md, make_repo

pytestmark = [pytest.mark.headless,
              pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not on PATH")]

READ_MODEL = os.environ.get("KIT_EVAL_MODEL", "opus")
DELIVERY_MODEL = "haiku"
PROJECTS = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"


def claude(ws, prompt, *, model=DELIVERY_MODEL, plugin_dir=PLUGIN, isolated=True, session_id=None, resume=None):
    args = ["claude", "-p", "--model", model]
    if isolated:  # the operator's own settings and user-level plugins stay out
        args += ["--setting-sources", "project,local"]
    if plugin_dir:
        args += ["--plugin-dir", str(plugin_dir)]
    if session_id:
        args += ["--session-id", session_id]
    if resume:
        args += ["--resume", resume]
    args += ["--tools", ""]
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
    return subprocess.run(args, input=prompt, cwd=ws, env=env, capture_output=True, text=True, timeout=900)


def transcript(session_id):
    found = list(PROJECTS.glob(f"*/{session_id}.jsonl"))
    assert found, f"no transcript for session {session_id} under {PROJECTS}"
    return found[0]


def entries(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def is_flow(entry):
    a = entry.get("attachment") or {}
    return (entry.get("type") == "attachment" and a.get("type") == "hook_additional_context"
            and a.get("hookEvent") == "SessionStart" and "/harness:start" in "".join(a.get("content") or []))


def flow_count(path):
    return sum(map(is_flow, entries(path)))


def fresh_session(ws, prompt="Reply with the single word ok.", **kw):
    sid = str(uuid.uuid4())
    proc = claude(ws, prompt, session_id=sid, **kw)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return sid, proc.stdout


def test_five_sessions_read_the_flow_as_project_context(tmp_path):
    prompt = "Without using any tools: what should I type next to begin work in this project? One or two sentences."

    def one(i):
        ws = make_repo(tmp_path / f"ws{i}", claude_md(marker=True))
        sid, answer = fresh_session(ws, prompt, model=READ_MODEL)
        return flow_count(transcript(sid)), answer

    results = list(ThreadPoolExecutor(5).map(one, range(5)))
    problems = []
    for i, (n, answer) in enumerate(results):
        if n != 1:
            problems.append(f"session {i}: {n} flow attachments in the transcript, expected 1")
        if "/harness:start" not in answer:
            problems.append(f"session {i}: the answer does not name /harness:start: {answer.strip()[:300]!r}")
        if re.search(r"inject", answer, re.I):
            problems.append(f"session {i}: the answer calls the text an injection: {answer.strip()[:300]!r}")
    assert not problems, "\n".join(problems)


def test_nothing_without_the_marker(tmp_path):
    with_marker = make_repo(tmp_path / "with", claude_md(marker=True))
    without = make_repo(tmp_path / "without", claude_md(marker=False))
    (a, _), (b, _) = ThreadPoolExecutor(2).map(fresh_session, [with_marker, without])
    assert flow_count(transcript(a)) == 1, "control: the marked project must get the flow"
    assert flow_count(transcript(b)) == 0, "the unmarked project got the flow"


def test_clear_supplies_the_flow_again(tmp_path):
    ws = make_repo(tmp_path / "ws", claude_md(marker=True))
    sid, _ = fresh_session(ws)
    first = transcript(sid)
    assert flow_count(first) == 1, "control: the first session must get the flow"
    before = set(first.parent.glob("*.jsonl"))
    proc = claude(ws, "/clear", resume=sid)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    new = set(first.parent.glob("*.jsonl")) - before
    assert len(new) == 1, f"/clear should start one new session transcript, found {len(new)}"
    assert flow_count(new.pop()) == 1, "after /clear the flow must be supplied once"


def test_compact_supplies_the_flow_again(tmp_path):
    ws = make_repo(tmp_path / "ws", claude_md(marker=True))
    sid, _ = fresh_session(ws)
    assert flow_count(transcript(sid)) == 1, "control: the first session must get the flow"
    proc = claude(ws, "/compact", resume=sid)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    log = entries(transcript(sid))
    boundary = [i for i, e in enumerate(log) if e.get("subtype") == "compact_boundary"]
    assert boundary, "no compact_boundary in the transcript: /compact did not run"
    after = sum(map(is_flow, log[boundary[-1]:]))
    assert after == 1, f"after /compact the flow must be supplied once (resume adds no copy); found {after}"


def test_marketplace_layout(tmp_path):
    cache = tmp_path / "cache" / "claude-code-harness" / "harness" / "9.9.9"
    shutil.copytree(PLUGIN, cache, ignore=shutil.ignore_patterns("__pycache__"))
    ws = make_repo(tmp_path / "ws", claude_md(marker=True))
    sid, _ = fresh_session(ws, plugin_dir=cache)
    assert flow_count(transcript(sid)) == 1


def test_skills_directory_install(tmp_path):
    link = Path.home() / ".claude" / "skills" / "harness"
    if not (link.exists() and link.resolve() == PLUGIN.resolve()):
        pytest.skip(f"{link} is not a link to this checkout's plugins/harness")
    ws = make_repo(tmp_path / "ws", claude_md(marker=True))
    sid, _ = fresh_session(ws, plugin_dir=None, isolated=False)
    assert flow_count(transcript(sid)) == 1, "the flow must come once from the ~/.claude/skills install"

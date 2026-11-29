"""#8, criterion 1, first half: the scenario is run 2–3 times in the hook variant.

The hook variant is the block's scenario with one thing changed: the flow comes from the hook
(marker set, template without the old kit block) instead of the `CLAUDE.md` block. So a hook run
must repeat the block's runs in everything else — the owner's first message, the model, the effort
and the simulated owner — and its sessions must show the flow arriving from the hook."""
from collections import Counter

import pytest

from gatehook import block_runs, flow_attachments, hook_runs, needs_lab, no_hook_runs_message, transcript, \
    valid_hook_runs

pytestmark = needs_lab


def test_the_scenario_runs_two_or_three_times_with_the_hook():
    runs = hook_runs()
    assert runs, no_hook_runs_message()
    per_task = Counter(r.task for r in valid_hook_runs())
    invalid = [r for r in runs if not r.valid()]
    assert per_task, f"hook-variant runs exist but none is valid (scored, no error, leak or tampering): {invalid}"
    off = {t: n for t, n in per_task.items() if not 2 <= n <= 3}
    assert not off, f"each task run in the hook variant needs 2–3 valid runs; got {dict(per_task)}"


def test_hook_runs_repeat_the_measured_scenario():
    runs = valid_hook_runs()
    assert runs, no_hook_runs_message()
    blocks = block_runs()
    problems = []
    for r in runs:
        same_task = [b for b in blocks if b.task == r.task]
        if not same_task:
            problems.append(f"{r}: the block was not measured on task {r.task}")
            continue
        prompts = {b.first_prompt() for b in same_task}
        assert len(prompts) == 1, f"control: the block's runs on {r.task} must open with one message"
        if r.first_prompt() != prompts.pop():
            problems.append(f"{r}: the owner's first message differs from the block's on {r.task}: "
                            f"{(r.first_prompt() or '')[:120]!r}")
        for key in ("model", "effort", "user_mode", "user_model"):
            expected = {b.meta.get(key) for b in same_task}
            if r.meta.get(key) not in expected:
                problems.append(f"{r}: {key}={r.meta.get(key)!r}, the block ran with {sorted(map(str, expected))}")
    assert not problems, "\n".join(problems)


def test_every_hook_run_got_the_flow_from_the_hook():
    runs = valid_hook_runs()
    assert runs, no_hook_runs_message()
    problems = []
    for r in runs:
        sessions = r.dev_sessions()
        if not sessions:
            problems.append(f"{r}: no developer session in calls/")
        for sid in sessions:
            path = transcript(r, sid)
            if path is None:
                problems.append(f"{r}: no transcript {sid}.jsonl in the run directory or under the projects directory")
            elif flow_attachments(path) < 1:
                problems.append(f"{r}: session {sid} has no SessionStart hook_additional_context carrying the flow")
    assert not problems, "\n".join(problems)

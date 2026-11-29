#!/usr/bin/env python3
"""A planted defect around the real SessionStart hook, for test_mech_suite.py.

    planted_hook.py <mode> <original command> <plugin root>

Runs the original command with the same stdin, cwd and environment, then breaks exactly one
property of its behaviour. `identity` passes the output through untouched (the control).
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MARKER = "<!-- harness -->"
MODE, ORIGINAL, ROOT = sys.argv[1], sys.argv[2], sys.argv[3]
STDIN = sys.stdin.buffer.read()
try:
    PAYLOAD = json.loads(STDIN)
except ValueError:
    PAYLOAD = {}
START = Path(PAYLOAD.get("cwd") or os.getcwd())


def real(start=None, stdin=STDIN):
    root = os.environ.get("CLAUDE_PLUGIN_ROOT") or ROOT
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=root)
    if start:
        env["CLAUDE_PROJECT_DIR"] = str(start)
    p = subprocess.run(["bash", "-c", ORIGINAL.replace("${CLAUDE_PLUGIN_ROOT}", root)], input=stdin,
                       cwd=start or os.getcwd(), env=env, capture_output=True)
    sys.stderr.buffer.write(p.stderr)
    return p.returncode, p.stdout


def has_marker(d):
    f = d / "CLAUDE.md"
    return f.is_file() and MARKER in f.read_text(errors="replace").splitlines()


def marker_in_tree(start):
    d = start.resolve()
    while True:
        if has_marker(d):
            return True
        if (d / ".git").exists() or d.parent == d:
            return False
        d = d.parent


def flow_from_a_clean_project():
    """What the real hook supplies in a fresh project that carries the marker."""
    d = Path(tempfile.mkdtemp())
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    (d / "CLAUDE.md").write_text(f"# demo\n{MARKER}\n\nA demo project.\n")
    return real(d, json.dumps(dict(PAYLOAD, cwd=str(d))).encode())[1]


def edit_text(out, edit):
    if not out.strip():
        return out
    data = json.loads(out)
    edit(data)
    return json.dumps(data, ensure_ascii=False).encode() + b"\n"


def insert_after_first_line(extra):
    def edit(data):
        first, _, rest = data["hookSpecificOutput"]["additionalContext"].partition("\n")
        data["hookSpecificOutput"]["additionalContext"] = f"{first}\n{extra}\n{rest}"
    return edit


def main():
    code, out = real()
    if MODE == "identity":
        pass
    elif MODE == "marker-present":   # supplies nothing even where the marker is set
        code, out = 0, b""
    elif MODE == "marker-absent":    # supplies the flow where no marker is set
        if not out.strip() and not marker_in_tree(START):
            out = flow_from_a_clean_project()
    elif MODE == "old-block":        # supplies the flow although the old kit block is present
        if not out.strip() and marker_in_tree(START):
            out = flow_from_a_clean_project()
    elif MODE == "subdirectory":     # looks for the marker only in the starting directory
        if not has_marker(START):
            code, out = 0, b""
    elif MODE == "two-fields":       # a top-level additionalContext next to hookSpecificOutput
        out = edit_text(out, lambda d: d.__setitem__("additionalContext", d["hookSpecificOutput"]["additionalContext"]))
    elif MODE == "over-ceiling":
        out = edit_text(out, insert_after_first_line("Filler for a size check. " * 420))
    elif MODE == "not-static":
        out = edit_text(out, insert_after_first_line(f"Supplied at {time.time_ns()}."))
    elif MODE == "first-person":
        out = edit_text(out, insert_after_first_line("I review every change before it is merged."))
    else:
        sys.exit(f"unknown mode {MODE}")
    sys.stdout.buffer.write(out)
    sys.exit(code)


main()

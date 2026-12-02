"""#3, criterion 1: a `SessionStart` command hook in `hooks/hooks.json`, matcher
`startup|clear|compact`, with the `hooks` path stated explicitly in `plugin.json`. (#2: the hook is
synchronous.)"""
import json

from hookflow import PLUGIN, REPO, declared_command, hooks_file, session_start_hooks, the_hook


def test_one_sessionstart_command_hook_is_declared():
    hooks = session_start_hooks()
    assert [h.get("type") for _, h in hooks] == ["command"], \
        f"expected exactly one SessionStart hook, of type command; got {hooks}"


def test_matcher_is_startup_clear_compact():
    group, _ = the_hook()
    matcher = group.get("matcher", "")
    assert sorted(matcher.split("|")) == ["clear", "compact", "startup"], \
        f"matcher {matcher!r} must name exactly startup, clear and compact (no resume, no fork)"


def test_hook_is_synchronous():
    _, hook = the_hook()
    assert hook.get("async") is not True, "an async SessionStart hook can miss the first turn"


def test_plugin_json_states_the_hooks_path():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    declared = manifest.get("hooks")
    paths = [declared] if isinstance(declared, str) else declared if isinstance(declared, list) else []
    assert any(isinstance(p, str) and (PLUGIN / p).resolve() == hooks_file().resolve() for p in paths), \
        f"plugin.json must state the hooks path explicitly (./hooks/hooks.json); it has hooks={declared!r}"


def test_command_does_not_pin_this_checkout():
    command = declared_command()
    assert str(REPO) not in command and str(PLUGIN) not in command, \
        f"the command must reach the plugin through ${{CLAUDE_PLUGIN_ROOT}}, not a local path: {command!r}"


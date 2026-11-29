"""#3, criterion 7, without a model: the hook works under both install paths. A marketplace
install copies only the plugin directory into a versioned cache path; the maintainer's install is
a symlink to `plugins/harness/` under a skills directory. Either way the hook must produce the
same text as from the source tree. The sessions under both paths are in test_headless.py."""
import shutil

from hookflow import PLUGIN, claude_md, make_repo, run_hook, supplied_text


def test_marketplace_cache_copy(tmp_path):
    repo = make_repo(tmp_path / "repo", claude_md(marker=True))
    expected = run_hook(repo)
    supplied_text(expected)
    cache = tmp_path / "home" / ".claude" / "plugins" / "cache" / "claude-code-harness" / "harness" / "9.9.9"
    shutil.copytree(PLUGIN, cache, ignore=shutil.ignore_patterns("__pycache__"))
    got = run_hook(repo, plugin_root=cache)
    supplied_text(got)
    assert got.stdout == expected.stdout


def test_symlink_under_a_skills_directory(tmp_path):
    repo = make_repo(tmp_path / "repo", claude_md(marker=True))
    expected = run_hook(repo)
    supplied_text(expected)
    skills = tmp_path / "home" / ".claude" / "skills"
    skills.mkdir(parents=True)
    (skills / "harness").symlink_to(PLUGIN, target_is_directory=True)
    got = run_hook(repo, plugin_root=skills / "harness")
    supplied_text(got)
    assert got.stdout == expected.stdout

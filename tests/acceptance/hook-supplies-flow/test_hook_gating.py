"""#3, criteria 2 and 4: the marker (a line `<!-- harness -->` in a CLAUDE.md) is found from the
working directory upwards to the repository root; the hook is silent without it, and silent
when the project's CLAUDE.md still carries the old kit block.

Every silence check has a contrast run in the same layout with the marker, so a hook that is
always silent cannot pass it."""
import pytest

from hookflow import MARKER, claude_md, is_silent, make_repo, run_hook, supplied_text


def test_marker_at_the_root_supplies_the_flow(tmp_path):
    repo = make_repo(tmp_path / "repo", claude_md(marker=True))
    supplied_text(run_hook(repo))


@pytest.mark.parametrize("root_claude_md", [
    None,
    claude_md(marker=False),
    claude_md(marker=False, extra="\nThis project uses the harness plugin.\n<!-- harness-refresh-ledger -->\n"),
], ids=["no CLAUDE.md", "CLAUDE.md without the marker", "near miss: harness in prose and another comment"])
def test_silent_without_the_marker(tmp_path, root_claude_md):
    supplied_text(run_hook(make_repo(tmp_path / "with", claude_md(marker=True))))
    proc = run_hook(make_repo(tmp_path / "without", root_claude_md))
    assert is_silent(proc), f"expected no output without the marker; got exit {proc.returncode}, {proc.stdout[:300]!r}"


def test_start_from_a_component_subdirectory(tmp_path):
    component = "# api\n\nRun `pytest` here.\n"
    repo = make_repo(tmp_path / "repo", claude_md(marker=True), {"services/api": component})
    at_root = run_hook(repo)
    supplied_text(at_root)
    below = run_hook(repo / "services" / "api")
    supplied_text(below)
    assert below.stdout == at_root.stdout, "a session started in a component must get the same flow text"


def test_search_stops_at_the_repository_root(tmp_path):
    supplied_text(run_hook(make_repo(tmp_path / "with", claude_md(marker=True))))
    outer = tmp_path / "outer"
    outer.mkdir()
    (outer / "CLAUDE.md").write_text(f"# not a repository\n{MARKER}\n")
    proc = run_hook(make_repo(outer / "repo", claude_md(marker=False)))
    assert is_silent(proc), f"a marker above the repository root must not count; got {proc.stdout[:300]!r}"


def test_silent_while_the_old_kit_block_is_present(tmp_path):
    supplied_text(run_hook(make_repo(tmp_path / "translated", claude_md(marker=True))))
    proc = run_hook(make_repo(tmp_path / "old", claude_md(marker=True, old_block=True)))
    assert is_silent(proc), \
        f"marker set but CLAUDE.md still carries the old kit block: expected silence; got {proc.stdout[:300]!r}"

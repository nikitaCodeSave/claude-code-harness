"""#7, criteria 3 and 4: M8 checks exactly eight commands, and no `/harness:trajectory` remains
under `plugins/`; `./evals/run.sh mech` exits 0.

The eight are #2's (Implementation Decisions → Commands): start, task, bugfix, tests, build, check,
wrap, skill.

How "M8 checks exactly eight" is shown, on a copy of the working tree (`tests/` and eval results
left out): the copy is made to ship nine commands (a planted user-invoked command that nothing
mentions) and seven (commands removed, every `/harness:<name>` mention of them pointed at
`/harness:start`, so each mention still resolves). Nothing else differs for M8, so M8 going red is
the count's doing. Each planted run must leave every other check group as green as the control, and
the control — the unmodified copy — must be green.

Criterion 4 (`./evals/run.sh mech` exits 0) is already true at this commit, so it has no test of
its own: it is the control's precondition, asserted by every planted test before its plant."""
import re
import shutil

import pytest

from wrapskill import EIGHT, PLUGIN, REPO, commands, copy_kit, failing_groups, fails, mech, section, set_command_count


def test_the_kit_ships_exactly_the_eight_commands():
    have = commands(PLUGIN)
    assert have == EIGHT, (f"the kit ships {len(have)} commands, not the eight of #2; "
                           f"extra: {sorted(have - EIGHT)}, missing: {sorted(EIGHT - have)}")


def test_no_harness_trajectory_remains_under_plugins():
    hits = [f"{p.relative_to(REPO)}:{i}"
            for p in sorted(PLUGIN.parent.rglob("*")) if p.is_file()
            for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1)
            if re.search(r"/harness:trajectory(?![\w-])", line)]
    assert not hits, f"/harness:trajectory remains under plugins/: {hits}"


@pytest.fixture(scope="module")
def pristine(tmp_path_factory):
    return copy_kit(tmp_path_factory.mktemp("kit") / "kit")


@pytest.fixture(scope="module")
def control(pristine):
    return mech(pristine)


@pytest.mark.parametrize("n", [9, 7])
def test_m8_fails_unless_the_kit_ships_eight_commands(pristine, control, tmp_path, n):
    assert control[0] == 0, f"the control run is red, so a red planted run would prove nothing:\n{fails(control[1])}"
    kit = tmp_path / "kit"
    shutil.copytree(pristine, kit, symlinks=True)
    have = set_command_count(kit, n)
    code, out = mech(kit)
    others = failing_groups(out) - {"M8"}
    assert not others, (f"with {n} commands, groups other than M8 went red ({sorted(others)}), "
                        f"so the plant changed more than the count:\n{fails(out)}")
    assert "M8" in failing_groups(out), \
        f"M8 stayed green with {n} commands ({sorted(have)}):\n{section(out, 'M8')}"
    assert code != 0, f"M8 went red but ./evals/run.sh mech exited 0 with {n} commands:\n{fails(out)}"

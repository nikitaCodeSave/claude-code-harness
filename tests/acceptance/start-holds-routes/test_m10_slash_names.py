"""#6, criteria 6 and 7: M10 — every `/name` in shipped text resolves to a `/harness:*` command, a
skill in the installed mattpocock-skills manifest, or a listed built-in; shown to fail on a planted
rename. `./evals/run.sh mech` exits 0.

How the rename is planted, on a copy of the working tree (`tests/` and eval results left out):
- in shipped text: one `/name` of each kind M10 resolves against a source other than the kit
  itself — a mattpocock-skills skill named bare and namespaced, and a built-in — is renamed to a
  name nothing provides, in a file that ships (a command, the flow text, the setup skill);
- upstream (user story 33, "so that an upstream rename does not silently break routes"): the
  shipped text stays, and the installed mattpocock-skills renames a skill the text names. The suite
  then runs as a user whose home holds that plugin: `HOME` and `CLAUDE_CONFIG_DIR` point at a stand-in
  whose `.claude/plugins` mirrors the installed plugin (registry, install cache and marketplace
  clone, at the same relative paths) with the skill renamed in its manifest, its directory and its
  frontmatter. This relies on one contract: M10 finds the *installed* manifest through the user's
  Claude config directory.

Each planted run has a control that differs only by the plant — the unmodified copy, or the
stand-in home with a faithful mirror — and must be green, so a red run is the rename's doing; and
the offending name must appear in the output, so the red is M10's and not another check's.

Criterion 7 (`./evals/run.sh mech` exits 0) is already true at this commit, so it has no test of its
own: it is the controls' precondition, asserted by every test here before its plant.

A rename of a `/harness:*` name is not planted here: M8 already fails on one at this commit."""
import shutil

import pytest

from routes import PLUGIN, REPO, copy_kit, fails, mech, rename_upstream, stand_in_home

SHIPPED = PLUGIN.relative_to(REPO)

# (shipped file, the /name as it stands, the name it is renamed to, what the output must name)
IN_TEXT = {
    "mattpocock skill, bare, in a command": ("skills/start/SKILL.md", "/to-spec", "/write-spec", "write-spec"),
    "mattpocock skill, namespaced, in the flow text":
        ("hooks/flow.md", "/mattpocock-skills:code-review", "/mattpocock-skills:review-code", "review-code"),
    "built-in, in the setup skill": ("skills/harness/SKILL.md", "/skill-doctor", "/skill-checkup", "skill-checkup"),
}
UPSTREAM = ("to-spec", "write-spec")  # the installed plugin renames it; the shipped text keeps /to-spec


@pytest.fixture(scope="module")
def pristine(tmp_path_factory):
    return copy_kit(tmp_path_factory.mktemp("kit") / "kit")


@pytest.fixture(scope="module")
def control(pristine):
    return mech(pristine)


@pytest.mark.parametrize("case", list(IN_TEXT))
def test_m10_fails_on_a_name_renamed_in_shipped_text(pristine, control, tmp_path, case):
    assert control[0] == 0, f"the control run is red, so a red planted run would prove nothing:\n{fails(control[1])}"
    rel, old, new, shown = IN_TEXT[case]
    kit = tmp_path / "kit"
    shutil.copytree(pristine, kit, symlinks=True)
    f = kit / SHIPPED / rel
    text = f.read_text()
    assert old in text, f"{SHIPPED / rel} no longer names {old}: nothing to rename for '{case}'"
    f.write_text(text.replace(old, new))
    code, out = mech(kit)
    assert code != 0, f"./evals/run.sh mech stayed green with {old} renamed to {new} in {SHIPPED / rel}:\n{fails(out)}"
    assert shown in out, f"./evals/run.sh mech went red but does not name {new}:\n{fails(out)}"


@pytest.fixture(scope="module")
def home_control(pristine, tmp_path_factory):
    """(exit code, output) of the suite as a user whose home mirrors the installed plugin faithfully."""
    home = stand_in_home(tmp_path_factory.mktemp("faithful"))
    return mech(pristine, home)


def test_m10_fails_when_the_installed_plugin_renames_a_skill_the_text_names(pristine, home_control, tmp_path):
    assert home_control[0] == 0, ("the suite is red as a user whose home mirrors the installed mattpocock-skills "
                                  "faithfully, so a red run with a renamed skill would prove nothing:\n"
                                  f"{fails(home_control[1])}")
    old, new = UPSTREAM
    assert f"/{old}" in (pristine / SHIPPED / "skills/start/SKILL.md").read_text(), \
        f"/harness:start no longer names /{old}: nothing for the upstream rename to break"
    home = stand_in_home(tmp_path)
    assert rename_upstream(home, old, new), f"the installed mattpocock-skills has no skill '{old}' to rename"
    code, out = mech(pristine, home)
    assert code != 0, (f"./evals/run.sh mech stayed green after the installed mattpocock-skills renamed "
                       f"'{old}' to '{new}' while shipped text still names /{old}:\n{fails(out)}")
    assert old in out.replace(new, ""), \
        f"./evals/run.sh mech went red but does not name /{old}:\n{fails(out)}"

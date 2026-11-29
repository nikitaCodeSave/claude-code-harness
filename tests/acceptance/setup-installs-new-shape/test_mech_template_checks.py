"""#4, criterion 6: the mechanical checks of the old template sections (M4, M9) are moved to the
hook text or deleted.

How it is observed: a copy of the working tree gets a root template of the new shape
(`fixtures/lean-template.md`, written from #2: purpose, *Commands*, *Boundaries* with the *Ask
first* defaults, the marker, about 25 lines, no *How we work*, no *Project knowledge*), and
`./evals/run.sh mech` runs on it. A suite that still checks the template for the old sections
goes red on a template that is right. The unmodified copy is the control: it must be green, so a
red run is the template's doing."""
import pytest

from setupshape import LEAN_TEMPLATE, ROOT_TEMPLATE, REPO, copy_kit, fails, mech


@pytest.fixture(scope="module")
def control(tmp_path_factory):
    kit = copy_kit(tmp_path_factory.mktemp("control") / "kit")
    return mech(kit)


def test_mech_accepts_a_root_template_without_the_old_sections(control, tmp_path):
    code, out = control
    assert code == 0, f"./evals/run.sh mech is red on the working tree itself, so this proves nothing:\n{fails(out)}"
    kit = copy_kit(tmp_path / "kit")
    (kit / ROOT_TEMPLATE.relative_to(REPO)).write_text(LEAN_TEMPLATE)
    code, out = mech(kit)
    assert code == 0, f"./evals/run.sh mech still checks the root template for the old sections:\n{fails(out)}"

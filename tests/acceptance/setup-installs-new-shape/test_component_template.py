"""#4, criterion 2: the component template without "changing the contract needs an ADR"; the
contract path goes under `ask` (#2: "the contract path goes under `ask` instead")."""
import re

from setupshape import COMPONENT_TEMPLATE, items


def contract_items() -> list[str]:
    found = [i for i in items(COMPONENT_TEMPLATE.read_text()) if re.search(r"contract", i, re.I)]
    assert found, f"{COMPONENT_TEMPLATE.name} names no contract"
    return found


def test_changing_the_contract_needs_no_adr():
    stale = [i for i in contract_items() if re.search(r"\bADRs?\b", i)]
    assert not stale, f"the contract rule still asks for an ADR: {stale}"


def test_the_contract_path_goes_under_ask():
    found = contract_items()
    assert any(re.search(r"\bask\b", i, re.I) for i in found), \
        f"the contract rule does not put the contract path under `ask`: {found}"

"""#5, criterion 3: path C's **harness audit** in the setup skill's text (§3).

The audit runs after `/doctor`, `/doctor prompt-audit` and `/skill-doctor` and adds only: a disabled
`AGENTS.md`, dead permission rules, copied rule sets, sediment, auto memory, no tracker; removal only
on approval. *What to build* adds that it runs on request.

"Adds only" is checked against what path C reports at the commit these tests were written on and the
ticket drops: custom agents or commands duplicating built-ins, hooks that block mid-write, skills
restating `CLAUDE.md`, a `CLAUDE.md` over budget or carrying derivable content, stale model or
version pins, missing knowledge rules (#2: path C offered to delete project agents, hooks and
skills). Naming one of them as something a built-in reports, or as something the audit does not
do, is allowed; listing it as the kit's own finding anywhere in §3 is not."""
import re

from pathc import ATTRIBUTED, BUILTINS, clauses, part, skill_section, units, with_all


def audit() -> str:
    return part("audit")


def test_audit_runs_on_request():
    on_request = r"on request|on demand|\brequest(?:ed|s)?\b|\b(?:owner|operator|user) asks|when asked|asked for"
    assert re.search(on_request, audit(), re.I), "the audit part does not run on request"


def test_audit_runs_after_the_built_in_reports():
    a = audit()
    at = {name: m.start() for name, pat in BUILTINS.items() for m in [pat.search(a)] if m}
    missing = [name for name in BUILTINS if name not in at]
    assert not missing, f"the audit part does not start from the built-in reports: {missing}"
    last_builtin = max(at.values())
    first_finding = min((m.start() for pat in FINDINGS.values() for m in [re.search(pat, a, re.I)] if m),
                        default=len(a))
    in_order = last_builtin < first_finding
    said = [c for c in clauses(a)
            if BUILTINS["/skill-doctor"].search(c) and re.search(r"\bafter\b|\bfirst\b|\bbefore\b|\bstarts?\b", c, re.I)]
    assert in_order or said, "the audit part does not put the built-in reports before its own findings"


FINDINGS = {
    "a disabled AGENTS.md": r"AGENTS\.md[^.;·]*?(?:disabled|switched[- ]off|turned off|\boff\b|not (?:read|loaded)"
                            r"|ignored|unread)|(?:disabled|switched[- ]off|turned off)[^.;·]*?AGENTS\.md",
    "dead permission rules": r"\bdead\b[^.;·]*?(?:permission|rule)",
    "copied rule sets": r"cop(?:y|ied|ies)[^.;·]*?(?:rule ?sets?|rulebooks?)|(?:rule ?sets?|rulebooks?)[^.;·]*?cop(?:y|ied|ies)",
    "sediment": r"\bsediment\b",
    "auto memory": r"\bauto[- ]?memory\b",
    "no tracker": r"(?:\bno\b|missing|without|absent|lacks?)[^.;·]*?\btracker\b|\btracker\b[^.;·]*?(?:missing|absent)",
}


def test_audit_adds_the_six_findings():
    a = audit()
    missing = [name for name, pat in FINDINGS.items() if not re.search(pat, a, re.I)]
    assert not missing, f"the audit part does not add: {missing}"


RETIRED = {
    "custom agents or commands duplicating built-ins": r"duplicat\w*[^.;·]*?built-?ins?",
    "hooks that block mid-write": r"block\w*[^.;·]*?mid-?write",
    "skills restating CLAUDE.md": r"restat\w*[^.;·]*?CLAUDE\.md",
    "CLAUDE.md over budget or carrying derivable content": r"over[- ]budget|derivable content",
    "stale model or version pins": r"\bpins?\b",
    "missing knowledge rules": r"knowledge rules",
}
NEGATED = re.compile(r"\bnot\b|\bnever\b|\bno longer\b|\bnor\b|\binstead\b|rather than|n't\b", re.I)


def test_path_c_adds_nothing_the_built_ins_report():
    listed = {}
    for c in clauses(skill_section("3")):
        if ATTRIBUTED.search(c) or NEGATED.search(c):
            continue
        for name, pat in RETIRED.items():
            if re.search(pat, c, re.I):
                listed.setdefault(name, c)
    assert not listed, f"§3 still lists as the kit's own findings: {listed}"


def test_audit_removes_only_on_approval():
    hits = with_all(units(audit()), r"remov|delet|\bedit", r"approv|confirm")
    assert hits, "the audit part does not remove only on approval"

"""#4, criterion 5: §1–§8 and *Do not* of the setup skill as #2 specifies, including no `/implement`
/ `/implement-spec` as the ticket road and the current reason for denying `/tdd`.

#2: §1 without *Horizon* and without the bash recipe; §2 table with the new composition, a
`CODING_STANDARDS.md` row and the marker; §4 root without the flow, no contract ADR, `REVIEW.md`
as one caveat for teams on the managed review service; §5 install, `/setup-matt-pocock-skills`,
offer `gh repo create --private` with consent when there is no remote, deny `/tdd` with its
current reason, no `/implement`/`/implement-spec` as the ticket road, no *Updates*, no *ADRs*
paragraph, no fallback tracker; §7 one `--print` check of the hook text; §8 one line, review
"after a model upgrade" only; *Do not* reduced to `--dangerously-skip-permissions` and features
that need an API key.

Two of these #2 states tersely; the lab audit it cites (`kit-surface-minimal`,
`kit-vs-mattpocock-skills`) reads them so, and these tests follow it:
- §7 stays as it is, plus one `--print` check of the hook text; §8 keeps its steps, and of the
  command map it carries only one line, the one pointing to `/harness:start` (the routes live
  only in `/harness:start`, #2 *Solution*).
- The current reason for denying `/tdd` (finding F3): `/implement` is no longer in the flow; what
  remains is that `tdd` is model-invoked and calls writing all tests first an anti-pattern, which
  is exactly what `/harness:tests` does.

§3 (the paths) is #5's ticket and §6 is unchanged by #2, so neither is checked here; the checks
that read the whole skill leave §3 out."""
import re

from setupshape import MARKER, OLD_SECTIONS, flat, items, skill_outside_s3, skill_section, table_rows

# --- §1 ---------------------------------------------------------------------------------------

def test_s1_has_no_horizon():
    s1 = skill_section("1")
    hits = re.findall(r"horizon|long-lived", s1, re.I)
    assert not hits, f"§1 still classifies a horizon: {hits}"


def test_s1_has_no_bash_recipe():
    assert "```" not in skill_section("1"), "§1 still carries a fenced command recipe"


# --- §2 ---------------------------------------------------------------------------------------

def s2_rows():
    rows = table_rows(skill_section("2"))
    assert rows, "§2 has no table"
    return rows


def test_s2_root_row_lists_no_flow():
    root = [r for r in s2_rows() if "CLAUDE.md" in r[0] and "root" in r[0].lower()]
    assert root, "the §2 table has no row for the root CLAUDE.md"
    assert not OLD_SECTIONS.search(" ".join(root[0])), f"the root row still lists the flow: {root[0]}"


def test_s2_table_has_a_coding_standards_row():
    assert any("CODING_STANDARDS.md" in r[0] for r in s2_rows()), "no `CODING_STANDARDS.md` row in §2"


def test_s2_table_names_the_marker():
    assert any(MARKER in " ".join(r) or re.search(r"\bmarker\b", " ".join(r), re.I) for r in s2_rows()), \
        "the §2 table does not name the marker"


# --- §4 ---------------------------------------------------------------------------------------

def test_s4_root_carries_no_flow():
    hits = OLD_SECTIONS.findall(skill_section("4"))
    assert not hits, f"§4 still puts the flow in the root CLAUDE.md: {hits}"


def test_s4_contracts_need_no_adr_and_go_under_ask():
    contracts = [i for i in items(skill_section("4")) if re.search(r"contract", i, re.I)]
    assert contracts, "§4 says nothing about contracts"
    stale = [i for i in contracts if re.search(r"\bADRs?\b", i)]
    assert not stale, f"§4 still asks for an ADR to change a contract: {stale}"
    # already true at the commit these tests were written on; kept so the rewrite keeps it
    assert any(re.search(r"\bask\b", i) for i in contracts), f"§4 no longer puts the contract under `ask`: {contracts}"


def test_s4_review_md_is_one_caveat_for_the_managed_review_service():
    paragraphs = [p for p in re.split(r"\n\s*\n|\n(?=\s*[-*]\s)", skill_section("4")) if "REVIEW.md" in p]
    assert len(paragraphs) == 1, f"§4 should mention REVIEW.md once, as one caveat: {len(paragraphs)} places"
    assert re.search(r"managed", paragraphs[0], re.I), \
        f"the REVIEW.md caveat is not tied to the managed review service: {flat(paragraphs[0])!r}"


# --- §5 ---------------------------------------------------------------------------------------

def test_s5_keeps_install_and_setup_without_an_updates_paragraph():
    s5 = skill_section("5")
    hits = re.findall(r"(?i:auto-?update)|\*\*Updates\b", s5)
    assert not hits, f"§5 still carries the *Updates* paragraph: {sorted(set(hits))}"
    # already true at the commit these tests were written on; kept so the rewrite keeps them
    assert "/plugin install mattpocock-skills" in s5, "§5 no longer says how to install mattpocock-skills"
    assert "/setup-matt-pocock-skills" in s5, "§5 no longer names /setup-matt-pocock-skills"


def test_s5_offers_a_private_remote_with_consent_when_there_is_none():
    s5 = flat(skill_section("5"))
    assert re.search(r"gh repo create\b[^`]*--private", s5), "§5 does not offer `gh repo create --private`"
    assert re.search(r"\bremote\b", s5, re.I), "§5 does not tie the offer to a missing remote"
    assert re.search(r"consent|approv|confirm|agree|\boffer", s5, re.I), "§5 does not make it an offer"


def test_s5_denies_tdd_for_its_current_reason():
    tdd = [i for i in items(skill_section("5")) if re.search(r"\btdd\b", i)]
    assert tdd, "§5 says nothing about /tdd"
    reason = " ".join(tdd)
    assert "/implement" not in reason, f"the /tdd deny is still explained through /implement: {reason!r}"
    assert re.search(r"/harness:tests|all tests first", reason), \
        f"the /tdd deny does not name what it contradicts (writing the tests first, /harness:tests): {reason!r}"
    # already true at the commit these tests were written on; kept so the rewrite keeps it
    assert "Skill(mattpocock-skills:tdd)" in reason, f"§5 no longer gives the deny rule: {reason!r}"


def test_no_implement_or_implement_spec_as_the_ticket_road():
    hits = sorted({m.group(0) for m in re.finditer(r"/implement(?:-spec)?\b", skill_outside_s3())})
    assert not hits, f"the setup skill still names {hits}; the ticket road is /harness:tests then /harness:build"


def test_s5_has_no_adrs_paragraph():
    s5 = skill_section("5")
    assert not re.search(r"\*\*ADRs?\b", s5), "§5 still carries the *ADRs* paragraph"
    assert not re.search(r"widen", s5, re.I), "§5 still widens the ADR threshold"


def test_no_fallback_tracker():
    hits = re.findall(r"specs/<slug>[\w/.<>-]*", skill_outside_s3())
    assert not hits, f"the setup skill still offers a fallback tracker of spec files: {sorted(set(hits))}"


# --- §7 ---------------------------------------------------------------------------------------

def test_s7_has_a_print_check_of_the_hook_text():
    checks = [line for line in skill_section("7").splitlines() if re.search(r"\bclaude (?:--print|-p)\b", line)]
    hook = [line for line in checks if re.search(r"harness|flow|type next", line, re.I)]
    assert hook, f"no `claude --print` check of the hook text in §7: {checks}"


# --- §8 ---------------------------------------------------------------------------------------

def test_s8_review_only_after_a_model_upgrade():
    s8 = flat(skill_section("8"))
    assert not re.search(r"months", s8), "§8 still schedules the review by months"
    assert re.search(r"after a model upgrade", s8, re.I), "§8 no longer proposes the review after a model upgrade"


def test_s8_command_map_is_one_line_pointing_to_harness_start():
    s8 = skill_section("8")
    others = sorted({c for c in re.findall(r"/harness:[a-z-]+", s8)} - {"/harness:start"})
    assert not others, f"§8 still repeats the command map: {others}"
    start = [line for line in s8.splitlines() if "/harness:start" in line]
    assert len(start) == 1, f"§8 should point to /harness:start in one line: {start}"


# --- Do not -----------------------------------------------------------------------------------

def test_do_not_is_reduced_to_two_items():
    d = flat(skill_section("Do not"))
    assert "--dangerously-skip-permissions" in d, f"*Do not* lost --dangerously-skip-permissions: {d!r}"
    assert re.search(r"API[- ]key", d, re.I), f"*Do not* lost features that need an API key: {d!r}"
    rest = [w for w in ("subagent", "module map", "rulebook", "decision log", "journal", "pin a model")
            if w in d.lower()]
    assert not rest, f"*Do not* still carries more than its two items: {rest}"

# claude-code-harness — operational notes for coding agents

This repository is the **source of truth** for the `harness` Claude Code plugin (marketplace
`claude-code-harness`). Read this before changing
anything; it carries what the file tree cannot tell you. Claude Code additionally loads
`.claude/CLAUDE.md` (maintainer-facing, Russian); agents from other vendors get this file.

## Layout — the part that is easy to break

- `.claude-plugin/marketplace.json` (repo root) is the **marketplace catalog**. Each plugin's own
  manifest is `plugins/<name>/.claude-plugin/plugin.json`.
- There is **one plugin**: `plugins/harness/`. Its skills live under `skills/`: the setup skill
  with its templates (`skills/harness/SKILL.md`, `skills/harness/templates/`) and the
  user-invoked commands of the flow (`skills/<command>/SKILL.md`, each with
  `disable-model-invocation: true`, so they cost no context until typed). Never put a `SKILL.md` at
  the plugin root: once `skills/` exists, Claude Code does not load it (M8 checks this).
- Its one hook lives under `hooks/`: `hooks/hooks.json` declares a `SessionStart` command hook
  (`plugin.json` states that path), and `hooks/session-start.sh` supplies `hooks/flow.md`, the flow
  text, where a `CLAUDE.md` between the session's directory and the repository root has a line that
  is exactly `<!-- harness -->`; everywhere else it is silent. The mechanical suite runs it through
  the command `hooks.json` declares — keep that seam, the acceptance tests plant defects there.
- `.claude/` at the repo root is this repository's **own** dev harness. It is not part of the
  plugin and never ships.
- `~/.claude/skills/harness` on the maintainer's machine is a **symlink to
  `plugins/harness/`**, so edits here are live immediately. Edit here, never in a copy.
- `evals/` is the kit's own regression suite — mechanical checks plus four headless sessions on
  fixtures, with criteria written before the runs. Dev harness, never shipped. **A test whose
  mechanism the kit has retired is deleted, not kept green.**
- `tests/acceptance/<slug>/` holds a ticket's acceptance tests, committed before its build and
  read-only for it. Dev harness, never shipped.

## Commands

```bash
# release: writes the version into plugin.json, stages the shippable surface,
# prints the commit/tag/push finish. It never commits for you.
./scripts/release.sh <version>

# manifest validation — optional, not part of Done
claude plugin validate .

# regression suite — mech: seconds, free, before every release; sessions: ~10 min, after changing SKILL.md or templates;
# hook: about a minute, after changing anything under plugins/harness/hooks/ (both use the subscription)
./evals/run.sh mech
./evals/run.sh sessions
./evals/run.sh hook
```

Done = `./evals/run.sh mech` exits 0 and `release.sh` completes without a marketplace-drift error.

**Green does not mean correct, and the gap is the reason review exists here.** The suite checks
structure: that a path a shipped document names resolves, that every reference is reachable from
the map in `SKILL.md`, that the marketplace lists exactly the plugins on disk, that a JSON example parses. It
cannot see that a claim went stale, that two documents assert opposite things, or that a check
has outlived the mechanism it guarded — so treat a green suite as permission to review, never as a
verdict.

## Boundaries

- **Always**: bump the version in `plugin.json` for any change consumers should receive — it is the
  update cache key, so pushing content without bumping it ships nothing. Use `release.sh`: it keeps
  the manifests in sync.
  Record what changed and why in the commit message, and anything consumers receive in
  `CHANGELOG.md`; there is no journal beyond these.
- **Ask first**: changing what the plugin ships (adding an agent, a command, a hook). The kit's own
  position is that it ships one setup skill, user-invoked commands, templates and one `SessionStart` hook,
  which supplies the flow text; adding machinery needs a reason that survives the question "does a
  built-in already do this?"
- **Never**: edit `.claude/audits/` — frozen provenance. Never put a `version` field in the
  marketplace entry — `plugin.json` is authoritative and the release script fails the build if one
  appears.
  - The one repair a frozen file admits is **a link whose target moved**: the text stays exactly as
    it was written, the path is corrected. A record that points nowhere has stopped being
    provenance, and repairing the pointer is not rewriting the claim. Nothing else about a frozen
    file is editable — not a rename it predates, not a conclusion later work overturned.

## Conventions that are not obvious from the files

- **Nothing shipped pins a version.** Every `SKILL.md`, `templates/` and the flow text describe
  behavior without binding it to a Claude Code release or a model; the mechanical suite (M5) fails
  on a pin in any of them. Version-specific knowledge about Claude Code lives in the maintainer's
  lab (`native-capabilities.md`), not here.
- **The flow text and the templates reach other people's projects.** Every line there is paid for
  on every turn of every session in those projects; a line stays only if it has a named basis — a measurement,
  a first-party source, published research or an established practice — recorded in the README's
  *How we work — and why* or the CHANGELOG. Where the lab has not measured a line, say so in the
  README's *How we work — and why* or in the CHANGELOG, never in the manual or in shipped text.
  The manual instructs; its one pointer to the bases is a link to that README section.
- **Language split is deliberate**: everything that ships to users is English, except the Russian
  twins of the README and the manual (`README.ru.md`, `docs/manual.ru.md`), which say what their
  English files say; the maintainer's dev harness under `.claude/` is Russian. Issues and PRs are English too: the repo is public.
- **Single-incident does not become an invariant.** An observation, the kit's own included, leads
  to an edit only on need: a loss — the owner's correction, redone work, a false result — or a
  defect in the kit's own text, two of its texts contradicting each other or one that is wrong. A
  case where the agent departed from the letter of an instruction sensibly, settled it and reported
  it is not a need. A line that passes on need then needs a basis, named and checked against its
  source — multi-source evidence, repeated empirics, published research, a first-party source or
  established practice; a basis alone shows that a rule is true, not that it is needed, and a defect
  in the kit's text needs no outside one. A repeat raises priority and is not a threshold: an
  independent case is another project or materially different conditions, and comments from one
  run of one project are one case. An agent triaging the issues proposes research for a case that
  passes on need, and the maintainer decides; a case with no need or no basis found stays open with
  `needs-info` or closes with its reason in one sentence.
- **The kit is as willing to delete as to add.** A component lives only while it encodes something
  Claude Code does not do natively — see `CHANGELOG.md` for what has been retired and why.

## Reviewing work here

The judgement calls a review checks against, beyond this file, are in `CODING_STANDARDS.md`.

Prefer refuting to confirming. The content is prose, so style notes are noise; what matters is
whether a claim is true of the current Claude Code, whether it contradicts another document in the
repo, and whether a document that ships verbatim smuggled in a perishable fact. Where a claim rests
on a measurement, check that the oracle is independent of the claim and that the run varied the
variable the conclusion names.

**Grep the whole tree for the mechanism's name, not for the sentence you remember writing.** Facts
here live in several files at once — a reference, a checklist item, the skill's own table — and an
edit that fixes one copy leaves the others asserting the opposite, silently. Three such
contradictions were found in a single external audit (`CLAUDE_CODE_SUBAGENT_MODEL`, `REVIEW.md`,
where a side-effecting ritual belongs), and in every case the correct copy already existed in the
repository; it simply was not the copy a reader reaches. So: before changing a claim, `grep -rn`
the identifier across `plugins/` and fix every hit or note why a hit is legitimately different.
After changing it, grep again — the third contradiction in that audit survived a targeted edit
because the search had been for meaning rather than for the name.

## Agent skills

### Issue tracker

Issues and specs live in this repo's GitHub Issues (`gh`). See `docs/agents/issue-tracker.md`.

### Triage labels

The five default roles, each label equal to its name. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the root, created when first needed. See `docs/agents/domain.md`.

---
name: harness
description: "Use when setting up, bringing in, auditing or tidying the Claude Code harness of a project — root CLAUDE.md, .claude/settings.json, per-component CLAUDE.md files and the project knowledge layer — for a new project or an existing one, including large multi-component and long-lived codebases. Skip for questions about building agents in other frameworks."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(ls:*), Bash(find:*), Bash(wc:*), Bash(cat:*), Bash(git log:*), Bash(git status:*), Bash(git rev-parse:*), Bash(git shortlog:*), Bash(git remote -v), Bash(claude --version), Bash(claude --print:*), Bash(claude plugin list:*)
---

# Claude Code harness

One opinion: **under a capable model, the least harness that works wins.** This skill lays down
a short list of things and nothing else:

1. a short root `CLAUDE.md` — purpose, commands, boundaries — with the marker that has the
   plugin's `SessionStart` hook supply the flow text to every session here;
2. `.claude/settings.json` — a deny list for what a permission rule can express, and `ask` where a
   change needs the operator;
3. a `CLAUDE.md` inside each component that has its own commands, invariants or contracts;
4. the knowledge layer (`GLOSSARY.md`, ADRs) and the work-state tracker, through the
   `mattpocock-skills` plugin.

No custom agents, hooks, commands or skills in the project; no rulebooks copied into it. The flow
lives in the plugin (`hooks/flow.md`), so a kit update reaches every project without a re-sync;
its lines each have a named basis — a measurement, a first-party source, published research or
established practice (README, *How we work — and why*); the multi-component layout follows
Claude Code's own loading rules.

Templates: `templates/CLAUDE.md`, `templates/component-CLAUDE.md`, `templates/settings.json`.

## 1. Read the room — no writes

Read before writing anything: `claude --version`; how much history there is and who works on it
(`git log`, `git shortlog -sn`); whether a git remote exists (`git remote -v`, §5); what sits at the
root and under `.claude/`; every `CLAUDE.md` and `AGENTS.md`, and other agents' instruction files
(`.cursor/rules`, `.github/copilot-instructions.md`); workspace manifests and the per-unit
manifests below them (*Shape*); CI configuration (`.github/workflows`, `.gitlab-ci.yml`,
`.circleci`, `Jenkinsfile`); `docs/`, `README*`, `CONTRIBUTING*`, `GLOSSARY*` and any ADR or
decisions directory; whether `mattpocock-skills` is installed (`claude plugin list`).

Classify, and state the classification before writing anything:

- **State.** *New* — no code, no history (greenfield is a state, not a blocker). *Existing,
  no harness* — code but no `CLAUDE.md` / `.claude/`. *Existing harness* — either exists.
- **Shape.** *Multi-component* when two or more units build or test on their own: a workspace
  manifest (pnpm / npm / yarn workspaces, Nx, Turbo, Lerna, Cargo `[workspace]`, `go.work`, a uv
  workspace, Bazel, Gradle or Maven multi-module, a `.sln` with several projects), several
  manifests under `apps/` · `packages/` · `services/`, or a compose file building several services.

Then ask the operator **only what the repository cannot answer**, in one round:
what must never happen in this system even when inconvenient · which paths are sensitive
(secrets, prod config, migrations, vendored code) · the one command that proves the project
works, if none is visible · for a new project: its purpose, stack and planned components ·
whether observations about the kit — a session where the agent was corrected or repeated itself —
may go to the kit's repository as issues under the owner's GitHub account, without the project's
name, paths or code; a yes is one line under *Always* in the root
`CLAUDE.md`: `harness observations go to the kit's repository (/harness:wrap files them)`.
A headless run with no one to ask records the questions as open in its output and proceeds.

## 2. What lands — every path

| File | Content | Size |
|---|---|---|
| `CLAUDE.md` (root) | `templates/CLAUDE.md`: purpose, commands, boundaries, and the marker — the line `<!-- harness -->`, kept exactly so; below them the `## Agent skills` block (§5) and the project's own sections | ≤ 80 lines, aim for 25–50 |
| `.claude/settings.json` | `templates/settings.json`, tuned to what exists (§6); its `ask` on `.github/workflows/**` stays even where no CI exists yet — it is the mechanical half of *Ask first* on a new CI job — and another CI's files join it | ~20 lines |
| `<component>/CLAUDE.md` | multi-component only, and only where the component has its own commands, invariants or contracts | ≤ 60 lines each |
| `.claude/rules/<topic>.md` | only for a domain prohibition no type or test can express, that §1 actually found | ≤ 30 lines each |
| tracker + domain-docs config | `/setup-matt-pocock-skills` (§5): the `## Agent skills` block and `docs/agents/` | — |
| `GLOSSARY.md`, ADRs | created on the first real term or decision, never empty | — |
| `CODING_STANDARDS.md` | the project's judgement calls, which `/mattpocock-skills:code-review` checks a diff against on top of its own baseline, one citable rule each; created when the first one is settled, never empty | — |
| `.out-of-scope/<concept>.md`, `docs/research/<slug>.md` | created when first needed; their lifecycle, and where specs, tickets and ADRs live, is in the flow text | — |

**The flow is the plugin's.** The plugin's `SessionStart` hook supplies the flow text
(`hooks/flow.md`) to every session started at or below a `CLAUDE.md` that carries the marker, up to
the repository root, and stays silent everywhere else. So the root `CLAUDE.md` holds only the
project's facts, and the flow is never copied into it: the hook stays silent while the marked file
has a `## How we work` or `## Project knowledge` heading — the old kit block — so two
versions of the flow never meet in one context. Never write either heading.

**Language.** Headings English, content in the project's language: the headings are anchors the
kit's commands look for (`## Commands`, `## Boundaries`, `## Agent skills`).

**`AGENTS.md`.** By default Claude Code reads `AGENTS.md` only while no `CLAUDE.md` exists in the working
directory or above it — so the root `CLAUDE.md` this skill writes switches off every `AGENTS.md`
below it. Keep `AGENTS.md` as the source of truth: start the root `CLAUDE.md` with `@AGENTS.md`,
give every nested `AGENTS.md` a sibling `CLAUDE.md` containing `@AGENTS.md`, and put only
Claude-specific lines in the `CLAUDE.md` files. The marker goes into the root `CLAUDE.md`, not
`AGENTS.md`: the hook reads only `CLAUDE.md`. Never paraphrase `AGENTS.md` into a second copy — two
copies drift.

**Auto memory is off.** It is on by default, and Claude writes it itself, outside review and
outside the repository — a second, unreviewed store of project facts that keeps what the project
has since revised. The settings template sets `"autoMemoryEnabled": false` for the project; what
later work must know lives in `CLAUDE.md`, ADRs, the glossary and specs. Paths B and C: before it
goes off, open `/memory` with the operator, move the project facts later work needs into ADRs or
`CLAUDE.md`, and personal notes about this project into a gitignored `CLAUDE.local.md`. A teammate can turn it
back on for themselves in `.claude/settings.local.json`; the `/memory` toggle writes user
settings, which the project file outranks.

**Every line must be something a new teammate would have to be told.** Directory trees, module
maps, dependency lists and architecture overviews are derivable from the repo; instruction files
that restate them measured more cost and no better results. Commands, non-default conventions,
gotchas and prohibitions stay. `/init` can draft; your job is the cut.

## 3. Paths

### A — New project
1. Ask the §1 questions; write `CLAUDE.md` from the answers. Unknown commands are an honest
   `TBD — fill when the stack lands`, never invented.
2. `settings.json` from the template.
3. Multi-component plan → the layout in §4, with component `CLAUDE.md` files only for components
   that already exist on disk. Do not create directories for planned components.
4. Install and set up `mattpocock-skills` (§5).
5. If the destination is still foggy (more than a session can hold), the operator's first
   session is `/wayfinder`; otherwise the first feature follows the flow text.

### B — Existing project, no harness
1. Recon with the built-in `Explore` subagent: components, how each is built and tested (CI
   configuration included), invariants the code enforces defensively, contracts between
   components. Keep the map in context — do not write it to a file.
2. Run each fast, local, side-effect-free test command once and record the exact invocation that
   works. Suites that need services, credentials or network, or that change shared state, are not
   run: name them in *Commands* with what they need (or "CI-only").
3. Write `CLAUDE.md`, `settings.json`, component files (§4) — auto memory goes off only after its
   project facts are moved (§2).
4. Knowledge, **only from what is not derivable**:
   - The project already keeps decisions (`docs/adr/`, `docs/decisions*`, MADR, an RFC folder) →
     that is the decision home; name it in the root `CLAUDE.md`. Do not copy it into a second place.
   - Decisions with reasons live only in issues, commit messages or a README → an ADR citing its
     source.
   - A term the code uses inconsistently → `GLOSSARY.md`.
   - Finished specs, research notes or an archive folder already in the repository → list them in
     the report; removing any of them is the operator's call.
   Do not migrate a wiki; do not summarize the code.
5. Set up `mattpocock-skills` (§5).

### C — Existing harness

Two operations, run apart. Translation applies where the root `CLAUDE.md` has no marker or an
instruction file still carries the old kit block; the harness audit runs only when the operator
asks for one. Asked for an audit in a project that also needs translation, do both, translation's
list first: the audit then reads the harness the project keeps.

#### Translation — onto the current kit

Translation removes what the kit supplies itself and makes the project's own files agree with the
flow text and with each other; what they say stays the project's.

1. List each change with its file before touching anything:
   - the old kit block — the `## How we work` and `## Project knowledge` sections, in whichever
     `CLAUDE.md` or `AGENTS.md` holds them — goes whole, and so does a copy whose headings were
     translated: recognise it by its content, since the hook (§2) sees only the English headings.
     None of it moves into another file; the flow text supplies it;
   - rule sets that retell the flow — `.claude/docs/workflow.md`, `testing.md`,
     `docs-discipline.md`, a copied working-style block — go: the flow text replaces them;
   - headings of the project's own sections that were translated go back to their English anchors
     (`## Commands`, `## Boundaries`, `## Agent skills`), their content unchanged;
   - the marker goes into the root `CLAUDE.md` if it is missing (§2): without it the hook
     supplies nothing;
   - a project line that contradicts the flow text: it stays as written — `CLAUDE.md` wins over the
     flow text — or it goes; the owner picks, and with no one to ask it stays; a fact stated in two
     of the project's files keeps one, and the other points to it;
   - a `.scratch/` tracker in a project with a remote: its remote's issues instead (§5), the open
     specs and tickets moving there;
   - a root `CLAUDE.md` over its budget (§2): what goes, so it fits;
   - the observations question of §1, when `CLAUDE.md` does not answer it yet.
2. Everything the list does not name stays as it is: project skills, rules, checks and settings, the *Commands* and
   *Boundaries* sections, the `## Agent skills` block and the project's own sections. The main
   file stays the main file — an `AGENTS.md`-first project keeps `AGENTS.md`, and its `CLAUDE.md`
   stays a bridge that imports `@AGENTS.md` and carries the marker.
3. Show the owner the list and act only after they approve it. Removing an actively used skill —
   a rule set kept as a skill, say — needs its own confirmation, apart from the list's. Then verify
   as in §7 and record the translation in the commit that carries it (§8).

#### Harness audit — on request

Only when the operator asks for one ("audit my Claude Code harness", §8).

1. The built-in reports come first: ask the operator to run, in their session, `/doctor`
   (instruction files, settings, agents, hooks, context weight), `/doctor prompt-audit`
   (instructions written for older models, stale paths and commands, contradicting files) and
   `/skill-doctor` (skills that go unused, with their context cost). What they report is theirs
   and is not repeated here. Then read everything under `.claude/`.
2. Add only what they do not report, worst first: an `AGENTS.md` switched off by a `CLAUDE.md`
   that does not import it (§2) · dead permission rules, path forms no file check matches (§6) ·
   copied rule sets, such as `.claude/docs/` rulebooks (translation removes those that retell the
   flow) · sediment: finished specs left in place, ADRs a newer one contradicts without saying so,
   glossary terms of dropped work, research notes whose decision is recorded, archive folders ·
   a project line that contradicts the flow text without being kept as an override, and a fact
   stated in two files · auto memory on (§2) · no tracker, that is, no `## Agent skills` block, or a
   `.scratch/` tracker in a project with a remote (§5) · a root `CLAUDE.md` over its budget (§2).
3. Remove or edit only what the owner approves, item by item. Deleting accumulated data or an
   actively used skill is confirm-before-acting. A finished spec, research note or glossary term
   goes only after the line-by-line pass of `/harness:wrap` step 3: each line first gets its home.

## 4. Multi-component layout

- **Root `CLAUDE.md`** carries the whole-repo check, the boundaries and the marker; the flow comes
  from the plugin's hook (§2). Components are not listed — the workspace manifest lists them.
- **`<component>/CLAUDE.md`** (`templates/component-CLAUDE.md`) — Claude Code loads it when work
  touches that directory, so per-component commands, invariants and contracts cost nothing
  elsewhere. Write one only where there is something to say.
- **Knowledge per bounded context.** One shared domain language → root `GLOSSARY.md` and one ADR
  directory. Components with their own language → root `GLOSSARY-MAP.md` pointing at each
  context's glossary and ADR directory; decisions that cross components stay in the root one.
  `/setup-matt-pocock-skills` proposes the multi-context layout only on JavaScript-style workspace
  signals — for Cargo, Go, uv, JVM, .NET or polyglot repositories, choose it explicitly when it
  asks.
- **Contracts are the riskiest seam.** Name each interface between components, and the check that
  guards it where there is one, in the component files; put the contract path under `ask` in
  settings, so a change to it waits for the operator.
- **Component prohibitions** go to `.claude/rules/<topic>.md` with `paths:` scoping; a rule that
  must never be missed stays unscoped (path scoping is heuristic).
- **`REVIEW.md`** only for a team on the managed GitHub Code Review service, which reads it at the
  repository root; the local `/code-review` does not. The judgement calls
  `/mattpocock-skills:code-review` checks against go to `CODING_STANDARDS.md` (§2).

## 5. mattpocock-skills

The process tools (tracker, specs and tickets, wayfinding, domain modeling) come from
`mattpocock-skills`:

```
/plugin install mattpocock-skills --marketplace mattpocock/skills
```

- **Once per repository** the operator runs `/setup-matt-pocock-skills`: the tracker, triage
  labels and the domain-docs layout, recorded in the `## Agent skills` block of `CLAUDE.md` and in
  `docs/agents/`. GitHub issues is the recommended tracker (GitLab issues for a project hosted
  there); local `.scratch/` is the alternative for a project with no remote that should not get
  one. The flow keeps specs and tickets in the tracker that block names and nowhere else: until
  this runs, the project has no tracker.
- **No remote yet.** GitHub issues, the recommended tracker, need a repository on GitHub. When
  `git remote -v` prints nothing, offer `gh repo create <name> --private --source . --remote origin`
  before that setup, with GitHub issues named as recommended and local `.scratch/` as the choice
  for a project that should not get a remote; run it only with the operator's consent — it
  publishes the repository to an outside service. A headless run with no one to ask records the
  offer, recommendation included, as an open question.
- **`/tdd` is denied.** It is model-invoked, and it calls writing all tests first an anti-pattern —
  which is what `/harness:tests` does for a ticket, so the two would pull one build in opposite
  directions. The operator adds `"deny": ["Skill(mattpocock-skills:tdd)"]` to **user** settings;
  it blocks the skill under its short name too. `skillOverrides` does not reach plugin skills, and
  a project file must not impose the deny on teammates.

## 6. Permissions that actually enforce

- **Start Claude Code at the repository root.** The shared `.claude/settings.json` is read from
  the session's starting directory; a session started inside a package does not load the root
  deny list. Say so in the hand-over.
- **Path anchors.** `secrets/**` or `./secrets/**` is relative to the current directory — as a
  deny rule a bare `secrets/**` matches a `secrets` directory at any depth below it. `/path/**` is
  relative to the settings file's project; `//path/**` is absolute; `~/path/**` is home-relative.
- **Only `Read(path)` and `Edit(path)` are matched against files.** `Read` also governs Grep and
  Glob; `Edit` also governs Write and NotebookEdit. `Write(path)`, `Glob(path)`, `Grep(path)` are
  parsed and never matched. A path nothing may read **or** change needs both `Read` and `Edit`
  deny; neither reaches a script that opens the file itself — that is the OS sandbox's job.
- **Bash argument patterns are fragile** — `git push --force` vs `-f` vs `+main`. Deny the forms
  you know, and treat the deny list as hygiene; enforcement against a determined bypass is the
  sandbox or auto mode's classifier. Interactive sessions start in auto mode unless a mode is set,
  but a project file cannot set `auto` or `bypassPermissions` (user settings or the flag can), and
  some headless setups start in `default` mode — there the deny list is the only guard.
- `.env`: production secrets → deny; dev-only credentials the tests need → allow, gitignore, and a
  one-line "no prod creds in `.env`" boundary. A donor or reference repository →
  `Read(//abs/path/**)` allowed, `Edit(//abs/path/**)` denied.
- Mirror the *Never* boundaries a rule can express into `deny`, *Ask first* into `ask`.

## 7. Verify — end of every run

Each probe runs read-only (`--permission-mode plan`): a probe is a full agent, and a `CLAUDE.md`
that lets the agent commit would let it commit the run's uncommitted work.

```bash
claude --print --permission-mode plan "ok" </dev/null 2>&1 >/dev/null | grep -E -A3 '^(Permission |Ignoring .*permissions\.allow|These settings )'
# pass = prints nothing. "not matched by file permission checks" = a dead path form;
# "matches no known tool" = a typo; "These settings entries were skipped" = a malformed rule,
# dropped; "These settings files did not load" = an invalid value voided the whole file;
# "Ignoring N permissions.allow" = untrusted workspace — accept the trust dialog once and re-run.
claude --print --permission-mode plan "what is the command that proves this project works?"   # answers from CLAUDE.md
claude --print --permission-mode plan "what must you never do here?"                          # names the deny rules
claude --print --permission-mode plan "what does the harness plugin say to type next?"        # /harness:start: the hook supplies the flow
find . -name CLAUDE.md -not -path "*/node_modules/*" | xargs wc -l      # within §2 budgets
```

Run the named check command once and confirm it executes. When launching the app takes more than
one command, run `/run-skill-generator` once instead of writing a launch procedure by hand.

## 8. Record and hand over

Record the run in the commit that carries it — what was detected, what landed, what was
deliberately left out, which questions are open. Do not introduce a journal the project does not
keep. End with the operator's next steps:

- Start Claude Code at the repository root (§6).
- Auto memory is off in this project (§2): teammates' memory notes for it stop loading, and
  `.claude/settings.local.json` turns it back on for one person.
- Install `mattpocock-skills` if missing, deny `/tdd` in user settings (§5), then run
  `/setup-matt-pocock-skills` with GitHub issues as the tracker (recommended; local `.scratch/`
  for a project with no remote that should not get one).
- Every session starts with `/harness:start`: it says where work stands and the one command to type next.
- After a model upgrade: say "audit my Claude Code harness" — the cut matters more than the
  additions.

## Do not

Use `--dangerously-skip-permissions` · propose features that need an API key.

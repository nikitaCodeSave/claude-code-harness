# claude-code-harness

**English** · [Русский](README.ru.md)

**`harness` is a Claude Code plugin that sets up the working environment Claude Code needs in your
repository — and keeps it lean.** One skill reads your project and writes a short `CLAUDE.md`, a
permission file that actually enforces, a `CLAUDE.md` per component where one is needed, and a
place for the project's knowledge. From then on every Claude Code session starts with your
commands, your boundaries and the decisions made so far, and the plugin's `SessionStart` hook adds
a way of working that was measured — instead of a blank slate.

It works for a new repository, an existing one, and one that already has a harness, including
large multi-component codebases developed over months.

> One opinion drives it: **under a capable model, the least harness that works wins.** A line
> stays only if it has a named basis — a measurement, a first-party source, published research or
> an established practice; everything else is cut.

## Why use it

| The problem | What the plugin does about it |
|---|---|
| Each Claude Code session starts knowing nothing about your project. | A short root `CLAUDE.md` (about 25 lines from the template, never over 80): what the project is, the command that proves it works, what must never happen. Only what a new teammate would have to be told — nothing the model can read from the code. |
| A way of working copied into every project falls behind the kit, and mixes kit text with project text. | The flow lives in the plugin. Its `SessionStart` hook supplies the flow text to every session in a project setup has marked, again after `/clear` and after compaction, and stays silent everywhere else. Your `CLAUDE.md` holds only your project's facts, and a kit update reaches every project without a re-sync. |
| Harnesses grow until they cost more than they help: copied rulebooks, custom agents, hooks that block mid-write. | One setup skill, commands that cost nothing until typed, and one hook that supplies text and blocks nothing; no custom agents and no rulebooks copied into your repository. A harness audit, when you ask for one, starts from Claude Code's own reports and removes only what you approve. |
| The agent builds the wrong thing, or says "done" without proof. | The flow text: an interview before code, a spec with your interface copied verbatim, the build in the same session, "done" only with the command and its output, one review per change. Each line has a named basis — see [How we work — and why](#how-we-work--and-why). |
| Decisions get lost between sessions on a project that runs for months. | Terms go to a glossary, a decision that is hard to reverse to an ADR when it is made, deferred work to an issue; before editing an area a session searches the open issues for its terms. |
| A large repository: one instruction file can't fit every component. | A `CLAUDE.md` inside each component that has its own commands, invariants or contracts; Claude Code loads it only when work touches that directory. Contract paths between components sit behind `ask`. |
| Permission rules that look right and match nothing. | Only the rule forms Claude Code matches; a check at the end of every run prints any rule that is dead, malformed or ignored. |
| You open a session and don't know where to start, or how to make the agent work well. | `/harness:start` says where work stands and the one command to type next; the other commands carry the measured prompts, so you never type them by hand. |
| The project's own procedures get rediscovered in every session. | An operation the project needs a second time becomes a project skill in `.claude/skills/` — `/harness:skill` writes it from that session's trajectory and the primary sources the operation depends on, or shortens the skill that already covers it. |
| Projects that also use other agents (Codex, others) through `AGENTS.md`. | `AGENTS.md` stays the source of truth; `CLAUDE.md` imports it, because by default Claude Code reads `AGENTS.md` only while no `CLAUDE.md` is on the path. |

## How it works

```mermaid
flowchart LR
  subgraph repo["this repository = marketplace claude-code-harness"]
    plugin["plugin harness<br/>setup skill + 3 templates<br/>8 commands · SessionStart hook"]
  end
  sessions["every later Claude Code session"]
  you(["you: 'set up Claude Code harness in this project'"]) --> skill
  plugin --> skill["the skill runs in your repository"]
  skill --> claude["CLAUDE.md with the marker"]
  skill --> settings[".claude/settings.json"]
  skill --> comp["component CLAUDE.md files"]
  skill --> know["GLOSSARY.md · docs/adr/"]
  skill --> pocock["mattpocock-skills set up"]
  plugin --> hook["SessionStart hook"]
  claude -- "marker" --> hook
  hook -- "flow text" --> sessions
  claude & settings & comp & know --> sessions
```

**1. The skill runs once per setup or audit.** Claude Code picks it up from its description when
you say one of its phrases. It then:

1. **Reads the room, without writing.** Git history, `.claude/`, every `CLAUDE.md` and
   `AGENTS.md`, workspace manifests, CI, any existing decision log.
2. **Classifies the project.** Its state (new, existing without a harness, existing with one) and
   its shape (one component or several).
3. **Asks only what the repository can't answer**, in one round: what must never happen, which
   paths are sensitive, which command proves the project works, and whether observations about the
   kit may go to its repository as issues under your GitHub account, without the project's name,
   paths or code.
4. **Takes one of three paths.**
   - **New:** a harness with honest `TBD`s instead of invented commands.
   - **Existing:** maps the components, runs each test command once, and seeds the glossary and
     ADRs only from what the code can't tell.
   - **Already harnessed:** *translation* onto the current kit where the project has no marker or
     still holds the old kit block — it removes what the kit supplies itself, sets the marker and lists
     where the project's files contradict the flow text or each other, once you approve the list; and a *harness audit* when you ask for one — Claude Code's own
     reports first, then only what they miss, and removal only with your approval.
5. **Writes the files** from the templates below, with the marker `<!-- harness -->` in the root
   `CLAUDE.md`, and sets up the companion plugin.
6. **Verifies** the permission rules, that a fresh session can name the project's check command
   and its prohibitions and gets the flow text from the hook, and the line budgets.
7. **Hands over** in a commit that says what landed and what was left out.

**2. After that, your repository carries the harness and the plugin supplies the flow.** Claude
Code uses them on its own:

- the root `CLAUDE.md` loads in every session;
- a component's `CLAUDE.md` loads when work touches that directory;
- `.claude/settings.json` enforces the deny list;
- the plugin's `SessionStart` hook supplies the flow text when a session starts, after `/clear` and
  after compaction, wherever a `CLAUDE.md` between the session's directory and the repository root
  carries the marker. Elsewhere it is silent, and it stays silent while that `CLAUDE.md` still holds
  the copied flow, so two versions never meet in one context;
- the process tools from [mattpocock-skills](https://github.com/mattpocock/skills) — `/to-spec`,
  `/to-tickets`, `/wayfinder`, `/grill-with-docs` — run when you type them, and the domain docs
  they set up have a session read the glossary and the ADRs that touch an area.

**3. Day to day, you type commands.** Every session starts with `/harness:start`, which names the
command to type next; the rest of the flow is a handful of commands that carry its prompts — see
[Commands](#commands) and the [manual](docs/manual.md).

## What lands in your repository

| File | What it holds |
|---|---|
| `CLAUDE.md` (≤ 80 lines, about 25 from the template) | Purpose · *Commands* (the whole-repo check, a single test, CI-only checks) · *Boundaries* (always / ask first / never) · the marker `<!-- harness -->`; below them the `## Agent skills` block and the project's own sections. Starts with `@AGENTS.md` where the project keeps one. The flow is not copied here: the hook supplies it. |
| `.claude/settings.json` | `deny` for secrets, `.git/`, force-push and hard reset; `ask` for push, rebase, amend and edits to `.github/workflows/**`; read-only git commands allowed; auto memory off. Tuned to what the project has. |
| `<component>/CLAUDE.md` (≤ 60 lines) | Only in a multi-component repository, and only where a component has its own commands, invariants or contracts; a contract path goes under `ask`. |
| `GLOSSARY.md`, `docs/adr/` | Created on the first real term or decision, never empty; an ADR only for a decision that is hard to reverse, surprising without its context and the result of a real trade-off. In a project that already keeps decisions, that log stays the home. |
| Specs and tickets | In the tracker the `## Agent skills` block names — GitHub issues (recommended), GitLab issues for a project hosted there, or `.scratch/<feature>/` for a project with no remote that should not get one; `/setup-matt-pocock-skills` sets it up once per repository. Nowhere else; closed when finished, never archived. |
| `CODING_STANDARDS.md` | The project's judgement calls the review checks a diff against, one citable rule each — a name, the rule, why. Written in the session that settles one, or by `/harness:wrap` when that session did not; created with the first, never empty. |
| `.out-of-scope/<concept>.md`, `docs/research/<slug>.md` | Created when first needed: a "no" later work must remember, and research for a decision still open. |

## Repository layout

```
.claude-plugin/marketplace.json   the marketplace catalog: one plugin
plugins/harness/                  the plugin — the only thing that ships into Claude Code
  .claude-plugin/plugin.json      name, description, version (the update key), the hooks path
  skills/harness/SKILL.md         the setup skill: the run described above
  skills/harness/templates/       CLAUDE.md · component-CLAUDE.md · settings.json
  skills/<command>/SKILL.md       the commands: start, task, bugfix, tests, build, check, wrap, skill
  hooks/hooks.json                the SessionStart hook: at startup, after /clear and compaction
  hooks/session-start.sh          looks for the marker and prints the flow text, or nothing
  hooks/flow.md                   the flow text
docs/manual.md                    the manual: install, every session, the routes, the Pocock skills, between sessions, don't
evals/                            the kit's own regression suite: mechanical checks + sessions on fixtures
scripts/release.sh                the release ritual (maintainers)
CHANGELOG.md                      every change, and what to do when updating
```

## Install

```
/plugin marketplace add nikitaCodeSave/claude-code-harness
/plugin install harness@claude-code-harness
/plugin install mattpocock-skills --marketplace mattpocock/skills
```

The second plugin brings the process tools the flow points at, and the tracker where specs and
tickets live: `/setup-matt-pocock-skills` records it once per repository.

Make these settings once, in your **user** settings (`~/.claude/settings.json`). Merge them into
the file you have:

```json
{
  "extraKnownMarketplaces": {
    "claude-code-harness": {
      "source": { "source": "github", "repo": "nikitaCodeSave/claude-code-harness" },
      "autoUpdate": true
    },
    "mattpocock": {
      "source": { "source": "github", "repo": "mattpocock/skills" },
      "autoUpdate": true
    }
  }
}
```

- **`autoUpdate`** turns on updates, which are off by default for third-party marketplaces. If
  your settings set `DISABLE_AUTOUPDATER`, `DISABLE_UPDATES` or
  `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, plugin updates also need
  `"FORCE_AUTOUPDATE_PLUGINS": "1"` under `env`.
- **Verified in the terminal.** The setup runs and the hook's delivery of the flow were checked
  through Claude Code's command-line interface. Other surfaces — VS Code, the desktop app, Remote Control, Windows — are
  not verified.

## Use

Open the project at its root and say:

> **"set up Claude Code harness in this project"**

The same phrase works in every state; the skill picks the path from what it reads. Then:

- **Once per repository:** run `/setup-matt-pocock-skills` (tracker, labels, where domain docs
  live).
- **Every session:** start Claude Code at the repository root — the shared settings and their
  deny list load from the directory a session starts in — and type `/harness:start`.
- **A project whose `CLAUDE.md` still holds the copied flow:** the hook stays silent there, and
  `/harness:start` proposes translation first — say "move this project's harness onto the current
  kit".
- **After a model upgrade:** say **"audit my Claude Code harness"** — it starts from Claude Code's
  own reports, and the cut matters more than the additions.

## Commands

The plugin's commands carry the way of working, so you work on the task instead of on the agent.
They are user-invoked: none of them costs context until you type it.

You need to remember one. `/harness:start`, first thing in a session or whenever unsure, reads
where work stands and names the one command to type next, with its argument filled in; the routes
between the commands live there. The others:

- `/harness:task <what you want>` — interview, a spec when the interview asked something, build in
  the same session.
- `/harness:bugfix <the bug>` — a failing test first, then the fix.
- `/harness:tests <ticket>` — acceptance tests from a ticket's criteria, in their own session,
  committed for the build, with a comment on the ticket that maps each criterion to its tests.
- `/harness:build <ticket>` — the build against those tests, in a fresh session; the tests stay
  untouched, and a wrong one stops the build with a comment on the ticket.
- `/harness:check` — for a risky change: a fresh read-only reviewer against the spec, then the
  fixes, at most three rounds.
- `/harness:wrap` — end of the session: what was not recorded in time, transition narrative,
  closures, an observation only when one is due, commit, and the pull request — opened and merged
  with a merge commit — for a change on its own branch; a short report, status first.
- `/harness:skill <what it does>` — an operation needed a second time becomes a project skill, or
  the skill that covers it gets shorter.

The [manual](docs/manual.md) walks through when each comes up.

## How we work — and why

The flow text every set-up project gets from the hook, with what each line rests on. Measured in
the maintainer's lab with a hidden test oracle, N=3 per cell, a frontier model implementing and a
second model playing the product owner; a script write-protected stages from each other, and the
repositories carried no `CLAUDE.md` unless the arm under test put the flow there. Two rigs:

- **single session** — 63 runs on three small single-language tasks with hidden requirements;
- **multi-session** — 9 runs of one project built as three features in new sessions, with an owner
  who keeps no memory between features and states some decisions only once, "for later".

- **Interview before code**, then write the spec (single session). Where the owner did not correct
  the agent's final report: without the interview, full acceptance in 3 of 9 runs; with it, 7 to 9
  of 9, depending on where the build ran. An owner who corrected the report got 5 of 9 without the
  interview, by doing that correcting themselves. The spec is written only when the interview asked
  something; otherwise the commit message carries what and why. `/harness:task`'s prompt differs
  from the measured one in four places, none re-measured: its interview asks only what the owner
  alone can decide (a choice that is cheap to reverse, the agent makes and records as decided, with
  why), the spec's condition, its "done" line, which does not require the whole suite, and a
  paragraph sending a trivial change to the main branch. Every miss the lab saw was an
  interview that never raised a rule the owner did not volunteer — the owner's knowledge, which the
  narrower interview is still meant to ask about. The owner's decision after a downstream project's use
  ([ADR 0006](docs/adr/0006-the-agent-closes-its-own-work.md)).
- **Grilling first, when the ask is not yet clear.** When the ask and its fixed interface cannot yet
  be stated in one message, the basic route starts with `/grill-with-docs`, then `/harness:task` in
  the same session; mattpocock-skills' own router, `ask-matt`, starts its main route there too. A
  grilling before the build is not measured on its own; the interview inside `/harness:task` is the
  measured default for an ask that is already clear.
- **The interface you fixed goes into the spec verbatim.** In a smoke run, one dropped interface
  line zeroed an acceptance suite.
- **Build in the session that wrote the spec.** Same session: 8 of 9 runs, the cheapest flow that
  held that rate. A fresh session building from the file alone: 7 of 9. With acceptance tests
  first written from the spec in a separate session, read-only for the implementer: 9 of 9.
- **The flow holds without a command; the commands are navigation.** With the flow as a block in
  the kit's `CLAUDE.md` and a plain request, sessions interviewed, wrote the spec and reported the
  test command with its output in 9 of 9 runs, full acceptance in 9 of 9; through `/harness:task`,
  8 of 9 — within noise. Across series, the block cost 1.7–2.4× the same flow typed as one prompt
  (medians); which of its parts that comes from is not separated. The interview, review and fix
  prompts inside the commands are the measured ones; `/harness:tests` and `/harness:build` adapt
  the measured whole-spec prompts to a ticket.
- **The flow from the hook, measured against the block** (the execution gate). The same three
  tasks, owner, model and effort; the kit as it ships — this flow text, supplied by the hook —
  against the copied block in `CLAUDE.md`, a different text measured a month earlier. Sessions
  interviewed, wrote the spec and reported the command in 9 of 9 runs, and 7 of 9 reached full
  acceptance against the block's 9 of 9: "worse", by the rule set before the runs. On the one task
  where the hook fell short, counting the follow-up runs, it reached 3 of 6 against the block's
  6 of 6 (three of them a same-day control), and this same text placed in `CLAUDE.md` with no hook
  reached 5 of 6, so a channel effect is not established. Every miss, in either channel, was an
  interview that never raised a rule the owner did not volunteer. The release went ahead on the
  owner's decision. The fallback, if a project observes the flow not being followed, is a
  kit-owned file in `.claude/rules/` without `paths` frontmatter, which Claude Code loads at launch
  with the priority of `.claude/CLAUDE.md`; it is neither built nor measured.
- **Work that won't fit one session**: tickets, each built in a fresh session from tests written
  beforehand from its criteria — an extension of the result above, not measured on its own. Only
  then: in the multi-session rig, a ticket flow without the tests-first step, run on features that
  fit one session, cost 11×, took five times the owner's turns and lost a decision.
- **One implementer at a time.** A pipeline with grilling, tickets, `/tdd` and 12–22 subagents
  reached the same acceptance at 3.1–4.4× the cost of a sequential flow (factors not separated); a
  controlled external study that isolated parallelism saw parallel subagents lose resolve rate on
  bounded tasks. A second one (ParallACT) ran Claude Code on a frontier model in a real repository
  with two requirements that touch the same code: agents working them in parallel met both in 16%
  of conflicting pairs and 57% of complementary ones, one agent holding both in 62% and 86%.
- **No test-first ritual.** A flow without it (with acceptance tests from a separate session)
  stayed within 0.05 mutation score of a `/tdd` pipeline; an external study found no gain at
  3–8.5× the tokens. A test must be able to fail, and "done" comes with the command and its output.
- **A test shows it can fail**: break the behavior it checks, see it fail on its own assertion,
  restore the code. In the same-session flow the agent that wrote the code also writes its tests,
  and such tests repeat the code's mistakes — in an external study, tests generated after faulty
  code found 14% of its errors against 25% for tests generated independently. Proving a check can
  fail is shared practice: mutation testing (Thoughtworks Technology Radar: Adopt, with agents
  running it in their loop), Paul Hammant's harness running each new test against the previous
  commit, Compound Engineering keeping a check only if it fails on the defect in a throwaway copy,
  and mattpocock-skills' `diagnosing-bugs` diffing a forced mutation against a pristine copy before
  trusting a red test. The lab has not measured its effect on acceptance.
- **The ticket route runs through the ticket.** On the route bigger than one session the tests come
  before the code, and the steps that would otherwise rest on memory are written on the ticket. The
  lab has measured none of them; each rests on the sources named.
  - *A test shows it can fail*, on the ticket route: when `/harness:tests` writes a test there is
    no code to break, so a test of an interface that does not exist yet may fail on its absence,
    and `/harness:build`, once the tests pass, breaks each behavior the criteria name once, sees its
    test fail on its own assertion and restores the code. The basis is the bullet above; a test
    that stays green is a wrong test. Chosen over a prototype before every build, which for tests
    through an interface is nearly the whole implementation, and over mutation tooling, a
    dependency with slow runs.
  - *A wrong test goes back to its authors.* `/harness:build` stops on a test it finds wrong and
    writes why on the ticket; a new `/harness:tests` session fixes only the tests that comment names
    and names its fix commit there, and a wrong criterion is the owner's to correct first. Practice
    sends a disagreement about a test back to its authors and a wrong criterion to the owner
    (Extreme Programming, Adzic's *Specification by Example*, Cucumber); tests written in a separate
    session and read-only for the build are the 9 of 9 above; and the ticket is the one thing the
    next fresh session reads. Chosen over keeping the reason only in the build's report, which is
    lost with the session.
  - *Each criterion has a row on the ticket*: its tests, "already true" with what holds it, or "not
    automatable" with how it is checked. Tracing the test basis to its tests, and checking a
    criterion by hand where automation does not fit, are established practice in ISTQB's
    Foundation Level syllabus (*Traceability between the test basis and testware*; *Acceptance
    test-driven development*), and the link between a criterion
    and its tests is recorded nowhere else for the build and the review's Spec axis. "Already true"
    is the row only for a criterion held by something that exists at the tests commit; one that
    holds only because the feature does not exist yet — "the new setting does not affect X" —
    keeps its test. The condition corrects the kit's own text and rests on no outside source: read
    to the letter, "a test that already passes means its criterion is already true" leaves such a
    criterion without a test, in a row that looks legitimate.
  - *A criterion that only asks for a document gets no test*; its row says it is checked at review
    against the ticket. Such a test checks a word, not the decision, and breaks once the ticket is
    done — the kit's own suite carried one that failed at every later release. ISTQB lists "using a
    test tool when manual testing is more appropriate" among the risks of test automation.
  - *The code does not know the tests*: it works for every valid input, with no test data and no
    branch that exists only for them. Anthropic's prompting guide, *Avoid focusing on passing tests
    and hardcoding*: "Implement a solution that works correctly for all valid inputs, not just the
    test cases. Do not hard-code values or create solutions that only work for specific test
    inputs." Anthropic's system cards document models special-casing tests.
  - *The red commit*: the tests commit fails by design until the build. A project whose
    `CLAUDE.md` requires every commit to be green and names no squash-merging is told before the
    commit that squash-merging
    keeps the main branch green; the method stays the project's to name.
  - *The build ends at its commit*: `/harness:build` names no step after it. One review stands
    between the build and `/harness:wrap`, the next step is `/harness:start`'s to name, and that a
    ticket closes with its merge is said in `/harness:wrap` and `/harness:start`. A build report
    that named `/harness:wrap` as what closes the ticket had an owner ask whether it was already
    time to run it. Chosen over naming the review in the build as the step in between.
- **A fix goes where it belongs**: a new rule the code can check becomes a check, not a new line
  of prose; the prohibitions under *Boundaries* stay where they are. First-party guidance: "If
  something has to happen every time, make it a hook, a deny rule, or a managed setting. CLAUDE.md
  is for guidelines, and Claude is allowed to decide a guideline doesn't apply." The same section
  of Claude Code's best practices adds the other half: "Whatever the scope, keep the enforced set
  small. Every hook and deny rule will occasionally fire when it shouldn't, and someone has to
  maintain each one." So a check is added only for a rule that has to hold every time, because
  each check is upkeep. Thoughtworks keeps
  agent instruction bloat on Caution: "First, convert any instructions you can into deterministic
  hooks or checks." Compound Engineering holds a lesson "in its cheapest durable form" — a test or
  lint rule before a standard or a document; mattpocock-skills' `/retro` sends a mechanical
  violation to a linter or CI. In an external study of `/retro`, harness changes proposed after a
  session removed the problem they targeted in 2 of 7 cases that could be judged and reduced it in
  one more. A judgement call goes to `CODING_STANDARDS.md`, something hard to find gets a pointer,
  and an operation needed a second time becomes a project skill. The lab has not measured the line.
- **Knowledge in files**: terms in the glossary, decisions — including ones stated "for later" — in
  ADRs, read before touching an area (multi-session). A frontier model kept earlier decisions in
  3 of 3 runs without the rule — it wrote them into a file on its own — and in 3 of 3 with it, at
  about +17% cost. In one smoke run outside the planned design, a weaker model kept 8 of 19 checks
  without the rule and 18 of 19 with it. The rule is insurance against one model's habit, not a
  measured gain on the frontier model. Months of accumulation — dozens of features, a spec that
  keeps growing — were not modelled. The flow text narrows it: an ADR only for a decision that is
  hard to reverse, surprising without its context and the result of a real trade-off — all three,
  as mattpocock-skills' ADR format asks — and deferred work as an issue in the tracker, searched
  before an area is edited. That threshold is not measured. No session journal beside them: it
  would duplicate the spec, the ADRs and git.
- **A decision is written when made, with the change that applies it**; the spec carries each
  decision its interview settled, with why and what it was chosen over, and `/harness:wrap` only
  catches what was missed. In the measured runs the ADRs were written this way — there was no
  end-of-session step. Grounds: where ADR practice names a moment, it is before or during the
  decision (Nygard's and Fowler's `proposed` status, AWS's review before acceptance); spec-driven
  tools record a task's decisions before code, with the reason and the rejected options (Spec Kit,
  OpenSpec); mattpocock-skills say "don't batch these up"; Claude Code's docs warn that an
  instruction given only in conversation may not survive compaction. Whether the moment changes
  what survives has not been measured.
- **Finished and dropped work leaves no files; a changed decision is marked.** A finished,
  reviewed spec is closed in the tracker once every line lives in a test, an ADR, the glossary or
  the commit message; work you explicitly drop goes too, with
  its tests, code and tickets; a replaced ADR gets the status `superseded by NNNN`, and sessions
  skip ADRs marked deprecated or superseded. `/harness:wrap` carries out each removal itself and
  commits the work first, so git keeps it; a project that wants to confirm removals puts them under
  *Ask first* in its `CLAUDE.md` ([ADR 0006](docs/adr/0006-the-agent-closes-its-own-work.md)). A
  spec or ticket whose remaining criteria were met outside the repository — the owner's production
  run, the owner's conclusion on a measurement — with no branch to merge is closed directly in the
  tracker, with a comment naming the evidence for each such criterion; merged work closes
  with its merge. GitHub's documentation gives the ground: "You can close an issue when bugs are
  fixed, feedback is acted on, or to show that work is not planned." A
  fact lives in one file, and another that needs it points there. Grounds: once
  its criteria are tests, a finished spec restates its own oracle and drifts from the code
  unnoticed — the maintainer's documentation rule puts the oracle before prose, after one live
  project where 55% of commits touched only Markdown to keep prose in step with code. Nygard's ADR
  format keeps a reversed decision and marks it superseded; mattpocock-skills offer the same
  statuses, plus `proposed`, as optional frontmatter, create these files only when there is
  something to write, and keep rejected requests in `.out-of-scope/`, deleting the file when a
  rejection is reversed; `_Avoid_` is their glossary format. Their writing guide names the same
  dynamic for agent instructions: stale layers settle because adding feels safe and removing feels
  risky. The lab has not measured the effect on sessions.
- **Auto memory off in the project.** First-party: it is on by default, Claude writes it itself,
  and a project setting turns it off. Memory written outside review and outside the repository keeps
  facts the project has revised; mattpocock-skills keep a project's language and decisions in
  reviewed, versioned files instead — the glossary and ADRs. The lab has not measured the effect. On
  an existing project, its project facts move into ADRs or `CLAUDE.md` first; a teammate can turn it
  back on for themselves in `.claude/settings.local.json`.
- **One review per change, by risk**: `/mattpocock-skills:code-review` for an ordinary change, the
  same review in every project, and `/harness:check` instead for a risky change — against the spec,
  correctness only, at most three rounds (first-party guidance: "a reviewer that's asked to find
  problems will always find something"). In the lab a spec review found issues in 3 of 18 runs,
  none that changed hidden acceptance. The measured review ran in a separate session;
  `/harness:check` hands the review to a fresh subagent for the same reason — a reviewer who has
  not seen the session's reasoning. The ordinary review is mattpocock-skills' own, which the kit
  already requires for the tracker: a Standards axis over a fixed baseline of Fowler's code smells
  (*Refactoring*, ch. 3) plus the standards files the repository keeps, `CODING_STANDARDS.md` among
  them, and a Spec axis that checks the diff against its issue. It is not a bug hunt — correctness
  rests on the acceptance tests and on `/harness:check`. One review for every project means two
  projects with the kit are reviewed for the same things
  ([ADR 0004](docs/adr/0004-one-review-in-every-project.md)); the choice is not measured. The
  findings of either review are handled one way: each reproduced before anything changes, every
  real one fixed in this change with none deferred to later work, the rest rejected in one sentence
  each. `/harness:check` reproduces, fixes and rejects its reviewer's findings the same way. Fixing
  them in the change itself rests on Google's guide for code reviewers: it is "usually best to
  insist" on the cleanup now, because one left for later usually "never happens". The guide sends a
  problem the change only exposes around it to a filed bug; the kit defers none. Not measured.
  `/harness:check` has one more outcome: a real finding whose fix would change an acceptance
  criterion or behavior the owner has already accepted is neither fixed nor rejected — it goes to
  the owner as a question. The basis is the kit's own text, where `/harness:build` and
  `/harness:tests` leave a criterion that is itself wrong to the owner; in a downstream project a
  fix changed output the owner had already accepted, at the cost of an extra commit pair and a
  review round spent on a change that was undone. Its reviewer's task
  names both ends of the change, the base commit and the head commit, and reads only what is
  committed, as the flow text and `/harness:start` say of every review: a reviewer that starts on
  another checkout then reads the change, not an empty diff. Neither line is measured.
- **Who reviews a pull request is set by risk, not by author**: green automated checks for a
  low-risk change, one person for a medium one, two people for a high one; sensitive paths and CI
  workflows always need a person; the person who directed the agent counts as one reviewer, and an
  agent's approval does not count as a person's. Basis: Anthropic's account of how its Claude Code
  team reviews. Not measured in the lab. `/harness:wrap` merges the pull request itself once its
  required checks pass; a team that needs these reviewers puts merging under *Ask first*, and
  `/harness:wrap` leaves the pull request open for them.
- **A substantive change on its own branch, committed before its review.** A change in behavior is
  substantive: it is built on its own branch, committed before its review, gets one review and
  arrives as a pull request. A change that leaves behavior as it is — documentation, comments,
  formatting, configuration that changes no behavior — is trivial: it is committed to the main
  branch without a review, a spec or `/harness:wrap`, and pushed where there is a remote. On the
  main branch, the command that makes
  the change's first commit creates the branch — `/harness:task` once the spec is in the tracker, or
  before the build when there is none, `/harness:tests` before it commits the tests,
  `/harness:bugfix` before the failing test — and `/harness:wrap` pushes it, opens the pull request,
  which names the issues it closes, and merges it; merging closes them, so a ticket that blocks
  another is merged before the blocked one starts. It merges with a merge commit, locally too, so
  every commit and its message — what changed and why, a removal committed on its own — stays on
  the main branch; a project whose `CLAUDE.md` names another method gets that method. The method
  is the owner's decision, chosen over squash, which leaves one commit per change and keeps of the
  others' messages what the repository's squash setting keeps. Basis: trunk-based development, where
  short-lived branches carry code review and CI and very small teams commit to trunk directly; the
  line between the two classes is the owner's decision
  ([ADR 0006](docs/adr/0006-the-agent-closes-its-own-work.md)). The review needs the commit:
  `/mattpocock-skills:code-review` reads only committed work against the merge-base with the main
  branch, which on the main branch with nothing committed is `HEAD` itself — an empty diff
  ([ADR 0005](docs/adr/0005-a-reviewed-change-is-built-on-its-own-branch.md)). Not measured.
- **Context at a phase boundary.** A subagent is for noisy output — a broad scan, long logs — not
  for saving context: Claude Code's best practices list "Use subagents to protect your context
  window" among what you can stop doing. At a boundary, continuing or `/clear` comes first and
  `/compact` last, the order Pocock's `ask-matt` gives its phase-boundary tree. After any
  compaction the owner, not a command, types `Re-read <the spec> before continuing.`: in the lab,
  the same instruction placed in `/harness:task` survived compaction in the summary, and the agent
  re-read the spec in 0 of 3 runs. Scope limits live in the spec because compaction is reported to
  drop them more often than requirements — one external study measured that, a second found
  compaction summaries keep few of the details a task needs; not verified here.
- **The owner starts the plugin's commands.** Asked for one in plain words, the agent does the rest
  of the request and asks the owner to type the command. The commands are user-invoked, and Claude
  Code's skills documentation says of `disable-model-invocation: true` that "Claude can't invoke
  the skill on its own": Claude Code blocks a call unless the owner's message carries the
  command's name with its slash. Without the line the agent learns it from a tool error, as it did
  in two projects. Chosen over letting the model start `/harness:wrap`. Not measured.
- **The project's `CLAUDE.md` wins where it says otherwise.** The flow text is the same in every
  project; a project that works differently — no pull requests, merging left to a person — says so
  once in its `CLAUDE.md`, and translation and the audit list a line that contradicts the flow text,
  so each one is kept as the project's override or removed. Two rules in one context with no
  precedence were what a downstream project ran into. The order is the one Claude Code gives its
  own settings, where a project's settings override the user's: the more specific scope wins. Not
  measured.
- **Observations about the kit go to the kit's repository, on opt-in.** `/harness:wrap` names a case
  where the owner corrected the agent, the agent repeated itself, or a kit instruction could not be
  followed as written or conflicted with the project's rules, in one line of its report; where
  the owner said yes at setup, a background subagent files it in the kit's repository, under the
  owner's GitHub account and without the project's name, paths or code, as a comment on a matching
  issue or a new one, so the session does
  not stop for it. The issue quotes the kit text with its path, says what happened, how the owner
  resolved it and what kit change is proposed, and marks what the owner did not decide; the
  subagent's brief is written from the session's records — the spec, the ticket, commit messages,
  committed files — not from memory, after observations filed from memory carried a wrong figure
  and decisions nobody made. An observation, the maintainer's own included, changes the kit only
  on need: a loss — the owner's correction, redone work, a false result — or a defect in the kit's
  own text. A line that passes on need is then written with a basis — research, a first-party
  source, established practice or a measurement — named and checked against its source. A repeat
  raises priority and is not a threshold: an independent case is another project or materially
  different conditions, and comments from one run of one project are one case. In one triage of 26
  observations a basis was found for almost every proposal, and every repeat came from one
  unattended run of one project. The agent triaging the issues proposes research for a case that
  passes on need, and the maintainer decides. The owner's decision; not measured.
- **Project skills from repetition** (`/harness:skill`). A skill comes from an operation the project
  needed a second time, not up front: Anthropic's skill authoring best practices build a skill from
  a completed task ("Complete a task without a Skill") and refine it "based on observed behavior
  rather than assumptions". Its steps are checked against the operation's primary sources, as
  mattpocock-skills' `research` investigates "against primary sources (official docs, source code,
  specs, first-party APIs)". Custom agents, hooks and rulebooks added to a project up front are
  paid for on every turn. The procedure, and the helpers the manual lists for writing and checking
  skills, are not measured; a few evals before tuning give a skill a check that can fail.
- **The routes through Pocock's other skills** sit where mattpocock-skills' own router, `ask-matt`,
  puts them: `/triage` for issues you did not write, onto the main route once triaged; `/research`
  and `/to-questionnaire` as detours whose results go into grilling; `/prototype` for a question
  only a runnable answer settles; `/improve-codebase-architecture` for code health, its pick taken
  into grilling as an idea. Each route builds with the kit's commands, not with Pocock's
  `/implement`. These routes, code health with `/improve-codebase-architecture` among them, are not
  measured. `/harness:start` names `/triage` for a failure report or a pile of issues to sort, and
  that session ends at filing: its *Next* names no build. Two independent cases stand behind the
  line, one with the owner's correction: "you are only supposed to file the issues". A bug that
  fits one session goes through `/harness:bugfix` whether or not it is filed as a ticket with
  acceptance criteria; the tests session and the build session are for tickets carved from a spec.
  No loss stands behind that line: without it two routes of `/harness:start` give different answers
  for one ticket. For a bug the test's independence comes from the bug itself — the test is red on
  the real failure before the fix. Chosen over sending every ticket with criteria through tests,
  then the build.
- **The root `CLAUDE.md` holds what a new teammate would have to be told**: the purpose, the
  commands with their real flags — the whole repository and a single test — the boundaries,
  always, ask first and never, and the conventions that differ from the default. First-party
  guidance draws the same line: "Only write down what Claude can't find by reading the repo, or
  what it would otherwise spend time rediscovering every session"; `/init` gives a draft, and
  "from there the work is mostly removing lines". A controlled study, *Evaluating AGENTS.md*, found
  that repository context files do not generally raise task success, for generated and
  developer-written files alike, and raise inference cost — by 20–23% on average for generated
  files and by up to 19% for developer-written ones; agents follow their instructions well, but
  repository overviews "are not helpful", and the files are useful "for specifying non-standard
  coding practices". So no directory tree, module map, dependency list or architecture overview.
  Commands early with their flags, and explicit boundaries, are lessons of GitHub's survey of over
  2,500 `agents.md` files, in a post that presents `agents.md` as Copilot's custom-agent files — a
  survey, not a measurement; the three tiers are the form its post recommends. Its advice on the
  project structure and the stack is left to the tree and the manifests, and the template does not
  take its advice on code examples, code-style and git-workflow sections or a persona. The
  boundaries a permission rule can express, *Never* and *Ask first*, are also enforced in
  `.claude/settings.json`, on the
  first-party line under *A fix goes where it belongs*; that guidance would move them out of
  `CLAUDE.md`, and the kit keeps them there too. A project that keeps `AGENTS.md` imports it from
  `CLAUDE.md` instead of retelling it: by Claude Code's documentation, by default `AGENTS.md` is
  read only while no `CLAUDE.md` is on the path. The budget — at most 80 lines, aiming at 25–50 —
  is the kit's own, below the 200 lines first-party guidance recommends: that guidance warns that
  a line gets lost in a long file, while a factorial study of Claude Code sessions found no
  detectable effect of a file's size on adherence. The lab has measured none of this bullet; it
  rests on the sources named.
- **Large, multi-component repositories** follow Claude Code's own loading rules: a component's
  `CLAUDE.md` loads only when work touches its directory, so its commands, invariants and contracts
  cost nothing elsewhere, and the shared settings load from the directory a session starts in, so
  sessions start at the root. A contract path sits under `ask`, so a change to it waits for the
  owner, and the component's `CLAUDE.md` names the check that guards it. Not measured.
- **The rest of the flow text rests on established practice; none of it is measured in the lab.**
  Two or three options with their trade-offs before a hard-to-reverse choice: an ADR records the
  options considered and their pros and cons (MADR's *Considered Options*), and mattpocock-skills'
  ADR format asks for a real trade-off. Such a choice is split out of a broader question or a batch
  of decisions, and a measured side effect on behavior the owner did not mention goes to the owner
  as a question before the commit instead of into the report as a known limitation. Both come from
  losses, in two different projects: a choice settled inside a batch approved at once cost an extra
  ticket with 33 acceptance tests, and a side effect shipped as a known limitation cost a second
  commit after the owner's correction. Anthropic's prompting guide (*Balancing autonomy and
  safety*) draws the same line for actions: "for actions that are hard to reverse, affect shared
  systems, or could be destructive, ask the user before proceeding" — it speaks of actions taken
  with tools, and the flow text applies it to design choices; the side effect rests on the owner's
  decision alone. Targeted tests while work is in progress and the full suite
  in CI: Fowler's *Continuous Integration* runs a fast commit build first and the slower suites in
  a second stage on the CI service. Fowler also has a developer build locally before pushing; the
  kit runs the full suite locally only when the owner asks, does not repeat a check that already
  ran and names one left unrun — the owner's decision
  ([ADR 0006](docs/adr/0006-the-agent-closes-its-own-work.md)), so in a project without CI the full
  suite runs only on request. The owner's approval before a new CI job: GitHub's
  hardening guide for Actions puts `.github/workflows` under code owners, so a change there first
  needs a designated reviewer's approval. Context decisions only at a phase boundary, once the state
  is in a file: Claude Code's warning, cited above, that an instruction given only in conversation
  may not survive compaction. `/wayfinder` for large,
  unclear work: mattpocock-skills' own routing sends a huge, foggy effort there.

## What it deliberately doesn't do

- **Little machinery.** One `SessionStart` hook, which supplies text and blocks nothing; no custom
  agents, and no rulebook copied into `.claude/docs/`. The commands are user-invoked and cost
  nothing until typed; project skills grow later, from tasks the project solved.
- **No enforcement of the process.** The flow text is a set of instructions. Only what a
  permission rule can express is enforced. In the measured runs sessions followed the flow
  unprompted (above); where a step is skipped, the manual gives the line to type.
- **No flow for subagents or other vendors' agents.** The hook supplies the main session; a
  subagent searches or reviews against the spec, and an agent reading `AGENTS.md` gets only the
  project's facts.
- **No journal, and no pinned model or Claude Code version** in your project's files.
- **Not a replacement for CI or human review.** The harness tells the agent how to work; your
  checks still decide what merges.

## Updating

The version in `plugins/harness/.claude-plugin/plugin.json` is what Claude Code compares. With
`autoUpdate` on, a new release arrives in the background of an interactive session and loads in
the next one. Otherwise run `claude plugin update harness@claude-code-harness`. The flow text
arrives with the plugin, so a project needs no re-sync; one whose `CLAUDE.md` still holds the
copied flow gets translation proposed by `/harness:start`.
[CHANGELOG.md](CHANGELOG.md) lists every change and what to do when updating.

## Developing the kit

- `AGENTS.md` holds the maintainer rules.
- `./evals/run.sh mech` runs the mechanical checks: JSON parses, links resolve, budgets, no version
  pins, no dead permission forms, no history in shipped instructions, the hook's gating and output,
  and every slash command the docs name resolving.
- `./evals/run.sh sessions` runs four headless sessions on fixtures; `./evals/run.sh hook` runs the
  hook's headless probes.
- `scripts/release.sh <version>` versions and stages a release.

The measurements behind the flow text come from the maintainer's lab; the README section above
states their conditions.

## License

MIT

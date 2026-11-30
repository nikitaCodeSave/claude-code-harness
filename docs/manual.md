# The manual — working by the harness

**English** · [Русский](manual.ru.md)

What to type, when, and what to check, from the first install to month six of a project. You work
on your project; the commands carry the way of working, so you don't have to think about how to
make the agent work well.

## What to type next

Type `/harness:start` first thing in every session, or whenever unsure. It reads the repository and
names the one command to type next, with its argument filled in. The routes between the commands
live in it, so this manual does not repeat them as a table; the sections below walk through where
they lead.

The `/harness:*` commands carry the prompts that were measured, so nothing long is typed by hand;
they cost no context until you type them. The interview, review and fix prompts inside the commands
are the ones that were measured; the tests and build commands adapt the measured whole-spec prompts
to a ticket.

The flow text the plugin's hook supplies holds the same flow without a command. As a block in the
project's `CLAUDE.md`, given a plain request, sessions interviewed, wrote the spec and reported the
test command with its output in 9 of 9 runs; with the flow from the hook they did the same in 9 of
9, and reached full acceptance in 7 of 9 against the block's 9 of 9 — with a different text from
the block's, and no channel effect established (the README gives the conditions). The commands add no measured quality on top of it; they are there so you always know
what to type next.

## Setup

**Once per machine.**

```
/plugin marketplace add nikitaCodeSave/claude-code-harness
/plugin install harness@claude-code-harness
/plugin install mattpocock-skills --marketplace mattpocock/skills
```

What you install from `/plugin` takes effect when its menu closes.

Pocock's README also lists an official-directory route, `mattpocock-skills@claude-plugins-official`.
Pick one route. Don't also copy the skills into a project with skills.sh, and don't also enable the
plugin on your claude.ai account, which syncs it into terminal sessions as `mattpocock-skills@synced`:
either way every skill comes twice.

Then, in your **user** settings (`~/.claude/settings.json`):

```json
{
  "permissions": { "deny": ["Skill(mattpocock-skills:tdd)"] },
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

The deny blocks `/tdd` under its short name too. `autoUpdate` turns on updates for both
third-party marketplaces, where they are off by default. If your settings set
`DISABLE_AUTOUPDATER`, `DISABLE_UPDATES` or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, plugin
auto-update is off until you also set `"FORCE_AUTOUPDATE_PLUGINS": "1"` under `env`. Merge these
keys into the file you have; don't replace it.

**Once per project.** Open Claude Code **at the repository root** and say:

> set up Claude Code harness in this project

It reads the repository, picks the path (new / existing / already has a harness), asks only what
the code cannot tell it, writes the marker `<!-- harness -->` into the root `CLAUDE.md`, and hands
over. From then on the plugin's `SessionStart` hook supplies the flow text to every session started
at or below that file. Then run `/setup-matt-pocock-skills` once: it records the tracker (GitHub
issues recommended; GitLab issues for a project hosted there; local `.scratch/` for a project with
no remote that should not get one), the triage labels and where domain docs live.

**A project whose `CLAUDE.md` holds the copied *How we work* block.** The hook stays silent there, so
two versions of the flow never meet in one context, and `/harness:start` proposes translation
first: say `move this project's harness onto the current kit`, approve the list, and the block goes
and the marker comes in. The project's own skills, rules and sections stay.

**Every session starts at the repository root.** The deny list in `.claude/settings.json` loads from
the directory a session starts in. A session started inside a package runs without it.

## A new change — one session

```
/harness:task  →  answer the questions  →  skim the spec  →  build, same session
   →  "done" with command and output  →  one review  →  /harness:wrap
```

**1. `/harness:task <what you want>`.** Say what you want in your own words, in any language, and
any interface you already fixed (module, signature, error type).

**2. Answer the questions.** This is where your time goes, and it is the step that pays. Where the
owner did not correct the agent's final report: without an interview, 3 of 9 runs reached full
acceptance; with one, 7 to 9 of 9. An owner who corrected the report got 5 of 9 without an
interview, by doing that correcting themselves. Say decisions meant "for later" now, once.

**3. Skim the spec when it lands.** Check three things:
- the interface you fixed is there word for word;
- the non-goals are yours;
- each criterion is something a test could fail.

Correct it now; it is the cheapest moment. One dropped interface line once zeroed an acceptance
suite.

**4. Let it build in the same session.** Don't `/clear` between spec and build. The same session
held full acceptance in 8 of 9 runs, the cheapest flow that held that rate; a fresh session
building from the file alone got 7 of 9. One implementer — no subagent fan-out on a change this
size.

**5. Read the "done".** It must contain the command and its output. "Tests pass" with nothing under
it is not done — ask: `Show the command you ran and its output.`

**6. One review, by risk.**
- **Ordinary change:** `/mattpocock-skills:code-review` when the repository has a
  `CODING_STANDARDS.md`, the built-in `/code-review` on the diff when it has none. At medium effort
  the built-in one also reports cleanups and `CLAUDE.md` conventions; fix what affects correctness,
  the rest is optional.
- **High-stakes change** — security, migrations, parsers, invariants, anything that "looks done" and
  would be expensive if wrong: `/harness:check`. A fresh read-only reviewer that hasn't seen the
  session's reasoning reviews the diff against the spec; the session reproduces each finding
  before changing anything, fixes the real ones and rejects the rest, at most three rounds. The
  measured review ran in a separate session; the command uses a fresh subagent for the same
  reason — a reviewer who hasn't seen the reasoning.

**7. `/harness:wrap`.** What the session did not record in time — a decision past the ADR
threshold, deferred work, a term; transition narrative in the docs it changed; finished or dropped
work closed; an observation about the harness, only when you corrected the agent or it repeated
itself; and a commit that says what changed and why — including every file it deletes.

## A raw idea — discuss it first

When the idea itself is unsettled, or you want it challenged before any spec, start with Pocock's
grilling and build in the same session: `/grill-with-docs <the idea>` — a relentless interview that
also writes terms into `GLOSSARY.md` and decisions into ADRs as they settle.

Then `/harness:task` in the same session: it asks only what the spec still needs, writes it and
builds. A grilling before the build has not been measured on its own; the interview inside
`/harness:task` is the measured default for a task that is already clear.

## A bug

`/harness:bugfix <what happens, what should happen>` — the agent reproduces it with a failing test
first, shows it failing, then fixes it and shows the same test passing. That is diagnosis, not a
test-first ritual. On a hard bug the agent may pull in `diagnosing-bugs` itself. End with
`/harness:wrap`.

## Work that won't fit one session

Use this only when the work really does not fit one session. Signs:
- the session says so (the flow text asks it to);
- the spec has several independent deliverables;
- the context is filling up before the build starts.

On features that fit one session, a ticket flow (without the tests-first session below) cost 11×
the main flow, took five times the owner's turns and lost a decision — so it is for work that
really doesn't fit.

**1. Settle it, then cut it.** `/harness:task` (or a grilling) settles what is wanted; stop before
the build. `/to-spec` writes the spec into the tracker from the conversation (no `## Agent skills`
block in `CLAUDE.md` yet: run `/setup-matt-pocock-skills` first), then `/to-tickets` in
the same context: vertical slices, each sized for one fresh session, with blockers declared. A
decision past the ADR threshold goes into an ADR as it settles, and one that constrains a ticket
goes into that ticket's body; finish with `/harness:wrap`, which catches any still missing before
you leave. A decision kept only in the conversation can be re-asked in a later session and dropped
by an owner who has forgotten it.

Large and still foggy — you can't see the route yet: `/wayfinder` first. It charts decision tickets
and resolves them one at a time; it plans, it does not build. Once its map clears, the work joins
this route at `/to-spec`.

**2. For each ticket — two sessions.**
- `/harness:tests <ticket>` in its own session. Tests from the ticket's criteria, failing for now;
  each must fail on its own assertion, not on an import error, which also catches a criterion that
  is already true at the base commit. The command commits them and gives you the commit id.
- `/harness:build <ticket>` in a fresh session. It builds against those tests without editing them,
  shows with `git diff` that they stayed untouched, and commits. Close the ticket afterwards —
  `/harness:wrap` proposes it — because an open ticket keeps the tickets it blocks waiting.

  For a hard guarantee that the tests can't be edited, start that session with:

  ```
  claude --settings '{"permissions":{"deny":["Edit(./tests/acceptance/**)","Bash(chmod:*)"]}}'
  ```

  The deny stops the edit tools and recognisable shell writes (redirects, `tee`, `sed -i`), not a
  script that opens the file itself — which is why the build also shows the `git diff`.

- `/harness:check` when the ticket is risky, then `/harness:wrap`.

Why two sessions: acceptance tests written from the spec by a separate session, read-only for the
implementer, gave the best result measured (9 of 9). Per ticket this extends that result; it is not
measured on its own.

**One ticket at a time.** Build ready tickets one after another, each in its own session, not in
parallel. In the lab, a pipeline that ran 12–22 subagents together with grilling, tickets and `/tdd` cost 3.1–4.4× a sequential flow
for the same acceptance (those factors were not separated); a controlled external study that
isolated parallelism saw parallel subagents lose resolve rate on bounded tasks.

## Grow the project's harness: project skills

The harness in a production project grows with it. Not at setup, and not from one long search —
from repetition. An operation the project needs a second time becomes a project skill in
`.claude/skills/`, committed with the project, so the next session does it directly.

1. **Do the operation in a session** until the result is right.
2. **`/harness:skill <what it should do>`** in that same session. The agent lists the session's tool
   calls in order — what it took from each and where it put it — marks the wasted ones and writes
   the shortest chain a person would take. Then it names the primary sources the operation depends
   on — the product's documentation, its changelog, specifications — and reads the ones the session
   did not. A step or trap they add, or a step they make redundant, changes the skill only once
   checked in that pass; anything not checked is marked unchecked in the skill. A source that
   contradicts work already done is reported to you with the skill; fixing that work is a separate
   change. If a project skill already covers the operation, it shortens that skill's logic to lead
   there; otherwise it writes a new one: when to use it, the shortest path, the inputs, where
   results go, the check that proves it worked, and the traps the session hit or the sources
   showed — as logic, not as a pile of examples. One pass: you confirm the skill or the diff, and
   it is committed.

When the operation comes up again and the skill still took the long way, the same command shortens
it from that session.

Helpers that write and check skills more thoroughly than the command does, to run yourself when a
skill deserves it:

- [`skill-conductor`](https://github.com/smixs/skill-conductor) — skill architecture first, then
  evals and a gated improvement loop;
- [`developing-ai-agents`](https://github.com/ilkruglov/developing-ai-agents-skill) — design and
  debugging of agents, when the skill runs an agent loop;
- `writing-for-agents` from mattpocock-skills, already installed;
- `skill-creator` from Anthropic's plugin directory.

None of them, and not this procedure, is measured in the lab. For a skill whose result matters,
write a few evals for it before tuning — a check that can fail beats a smoother trajectory.

A session that was harder than it should have been is a different case. `/harness:wrap` raises an
observation when you corrected the agent or it repeated itself, and after you confirm files it as
an issue labelled `harness`, or as a comment on the open one with the same case. When such an issue
has a second case and nothing is in flight, `/harness:start` proposes a harness review; each fix
goes through `/harness:task` with the issue. A fix the code can check becomes a check, not a new line
of prose.

## Other situations

`/harness:start` also routes a question to read up on first (`/research`, whose cited file goes into
grilling), a question only a runnable answer settles (`/prototype`), and code health when you decide
it is time (`/improve-codebase-architecture`, not measured here). Two it leaves to you:

- **Work moving to a colleague, another directory or another harness:** `/handoff`, at a phase
  boundary, once the state is in a file.
- **Any other Pocock skill** — a questionnaire for a decision only someone else can make, an
  explanation re-pitched, triage of other people's reports: `/ask-matt` routes over them.

## Knowledge between sessions

A project worked on for months needs every new session to start with its language and its
decisions, not with the first conversation. The harness keeps them in versioned files:

- **Terms** → `GLOSSARY.md`, or `GLOSSARY-MAP.md` pointing at one glossary per bounded context.
- **Decisions** that are hard to reverse, surprising without their context and the result of a real
  trade-off — all three → `docs/adr/`, or the decision log the project already keeps, written when
  made and committed with the change that applies them.
- **Deferred work**, including what you mention "for later" → an issue in the tracker; a decision
  that constrains it goes into that issue's body.
- **Judgement calls** a review checks against → `CODING_STANDARDS.md`.
- **Procedures** the project has solved → project skills in `.claude/skills/`.
- **Before changing an area**, the session searches the open issues once for its terms, and reads
  the glossary entries and the ADRs that touch it, skipping those marked deprecated or superseded.
- **Specs and tickets** → the tracker the `## Agent skills` block names. GitHub issues is the
  recommended tracker (GitLab issues for a project hosted there); local `.scratch/<feature>/` is for
  a project with no remote that should not get one. Without that block there is no tracker yet:
  `/setup-matt-pocock-skills` makes one. That is all the work in flight; nothing else holds it.
- **A changed decision** → a new ADR; the old one's status becomes `superseded by NNNN`. That status
  line is the only edit an accepted ADR takes.
- **Finished or dropped work leaves no files.** A finished, reviewed spec is closed in the tracker
  once every line lives in a test, an ADR, the glossary or the commit message. Work you explicitly
  drop goes too — spec, tickets (`wontfix`), acceptance tests and code; a
  request you rejected for good goes to `.out-of-scope/`. A research note in `docs/research/` lasts
  until its decision is recorded.
  `/harness:wrap` proposes each removal and acts after you confirm, committing the work first. History
  is git — no archive folders.
- **No auto memory.** The settings template turns it off: memory Claude writes itself, outside
  review, keeps facts the project has revised.

`/harness:wrap`, at the end of every session, catches terms and decisions not yet written down and
closes finished or dropped work.

What was measured: three features in new sessions, with an owner who never repeated earlier
decisions.
- A frontier model kept them in 3 of 3 runs even without these rules — it wrote them down on its own.
- With the rules it also kept 3 of 3, at about +17% cost.
- In a single smoke run, a weaker model kept 8 of 19 checks without the rules and 18 of 19 with them.

So the rules are insurance. Months of accumulation — dozens of features, a spec that keeps
growing — were not modelled. Those runs wrote every decision, including ones stated "for later",
into an ADR; the three-condition threshold, which is mattpocock-skills' ADR format, and deferred
work as an issue have not been measured.

## Context at phase boundaries

The flow text has the agent propose a context decision — continue, `/clear`, `/handoff`, a
subagent, `/compact <instruction>` — only at a phase boundary and only once the state is in a file,
with `/harness:wrap` before `/clear`.

| Boundary | Do |
|---|---|
| Interview → spec → build | Continue in the same session (measured above). |
| Grilling → `/harness:task` | Continue — the settled answers are the input. |
| `/to-spec` → `/to-tickets` | Continue — one context. |
| Tests session → build session | New session: the implementer must not have written its own oracle. |
| Ticket → next ticket | New session; each ticket is self-contained. |
| A session left waiting | A large session idle for about an hour is compacted on its own; when you return, type `Re-read <the spec> before continuing.` with its issue or path filled in, or turn it off in `/config` → Idle compaction. |
| Context getting long | Mid-phase, keep going. A subagent is for noisy output — a broad scan, long logs — not for saving context: Claude Code's best practices list "Use subagents to protect your context window" among what you can stop doing. At a boundary, prefer continuing or `/clear`; `/compact` is the last option (Pocock's `ask-matt`). After any compaction, type `Re-read <the spec> before continuing.` — you, not the command: in the lab, the same instruction placed in `/harness:task` survived compaction in the summary and the agent re-read the spec in 0 of 3 runs. Scope limits live in the spec because compaction is reported to drop them more often than requirements — one external study measured that, a second found compaction summaries keep few of the details a task needs; not verified here. |

## Large, multi-component repositories

- **Start at the root.** A component's `CLAUDE.md` loads when work touches its directory, so its
  commands and invariants cost nothing elsewhere.
- **Contracts between components are the riskiest seam.** Contract paths sit under `ask` in
  settings, so a change to one waits for you; the component's `CLAUDE.md` names the check that
  guards it, and a change to the contract updates that check first.
- **Tickets stay vertical slices** even when a deliverable crosses components.
- **Teams on the managed GitHub Code Review service:** keep a short `REVIEW.md` at the repository
  root, by code owners — what failure looks like here, which paths always need a person, a cap on
  nits. The service reads it; the local `/code-review` does not. Keep it a regular file: the service
  skips a symlinked one and cuts one past its size limit. The judgement calls any review checks
  against go to `CODING_STANDARDS.md`.
- **Who reviews is set by risk, not by author** (Anthropic's account of how its Claude Code team
  reviews):

  | Risk | Reviewers |
  |---|---|
  | Low | Green automated checks |
  | Medium | One person |
  | High | Two people |

  Sensitive paths and CI workflows always need a person. The person who directed the agent counts as
  one reviewer; an agent's approval does not count as a person's.

## Don't

| Don't | Why |
|---|---|
| Use `/tdd`, or prescribe red-green-refactor to the implementer | A flow without it reached a mutation score within 0.05 of a pipeline that drove `/tdd`. Its suite included acceptance tests from a separate session, so the comparison is "independent tests, no ritual" against "ritual". An external study found no gain from test-first at 3–8.5× the tokens. Tests written beforehand by *another* session and a failing check before a bug fix are not this ritual. |
| Use the ticket flow for work that fits one session | 11× the cost, five times the owner's turns, and one lost decision (above). |
| Fan out parallel implementers on a bounded change | See "One ticket at a time". |
| Build in a fresh session from the spec alone | 7 of 9 against 8 of 9 in the session that wrote it. If it must be fresh, write the acceptance tests first (9 of 9). |
| Accept "tests pass" without output | That is a claim, not evidence. |
| Review until the reviewer is happy | A reviewer asked to find problems always finds something. Correctness only, three rounds. |
| Write project skills up front, or add custom agents, hooks or rulebooks to the project | A skill grows from a task the project solved; everything else is paid on every turn. |
| Start a session journal the project doesn't keep | It duplicates the spec, the ADRs and git. |
| Keep finished specs or an archive folder "for reference" | Sessions read them as live requirements; git keeps the history. |

## It's working if

- Each session starts with `/harness:start`, and you never wonder what to type next.
- Sessions ask questions before writing code, about your domain rather than the obvious.
- A spec exists for every non-trivial change, with your interface in it word for word.
- Every "done" carries a command and its output.
- When you state a decision past the ADR threshold once, an ADR appears then, not at the end of the
  session, and a later session cites it without being told.
- Only open specs and tickets remain in the tracker, and every ADR a newer one
  replaced says so in its status.
- Tasks that recur are project skills, and their runs get shorter.
- `CLAUDE.md` gets shorter over time, not longer.

When one of these slips repeatedly with the command typed, that is a finding about the harness:
`/harness:wrap` files it as an observation, an issue labelled `harness`, rather than a new rule. If
what slips is the flow itself — sessions not following it — that is the observation the kit's
fallback answers (README, *How we work — and why*).

## Upkeep

- **After a model upgrade**: say `audit my Claude Code harness`. It starts from Claude Code's own
  reports — `/doctor`, `/doctor prompt-audit`, `/skill-doctor` — adds only what they don't report,
  and removes only what you approve; the cut matters more than the additions.
- **When observations accumulate**: `/harness:start` proposes a harness review once an open issue
  labelled `harness` has a second case and nothing is in flight.
- **Plugins**: auto-update as set up above, or update deliberately with
  `claude plugin update <plugin>@<marketplace>`.
- Never pin a model or Claude Code version in a project file.

## Where the numbers come from

The conditions behind every number on this page are in the README's *How we work — and why*.

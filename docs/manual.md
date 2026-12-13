# The manual — working by the harness

**English** · [Русский](manual.ru.md)

What to type, what you see and what to check, from the first install on. Each route below is a
piece of work laid out as the sessions it takes.

## Install and the setup session

**Once per machine.** Install both plugins:

```
/plugin marketplace add nikitaCodeSave/claude-code-harness
/plugin install harness@claude-code-harness
/plugin install mattpocock-skills --marketplace mattpocock/skills
```

What you install from `/plugin` takes effect when its menu closes. Pocock's README also lists an
official-directory route, `mattpocock-skills@claude-plugins-official`. Pick one route. Don't also
copy the skills into a project with skills.sh, and don't also enable the plugin on your claude.ai
account, which syncs it into terminal sessions as `mattpocock-skills@synced`: either way every
skill comes twice.

Then merge these keys into your **user** settings, `~/.claude/settings.json`; don't replace the
file:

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

`autoUpdate` turns on updates for both third-party marketplaces, where they are off by default. If
your settings set `DISABLE_AUTOUPDATER`, `DISABLE_UPDATES` or
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, plugin auto-update stays off until you also set
`"FORCE_AUTOUPDATE_PLUGINS": "1"` under `env`. Without auto-update, update deliberately:
`claude plugin update <plugin>@<marketplace>`.

**Once per project — the setup session.** Open Claude Code **at the repository root** and say:

> set up Claude Code harness in this project

It reads the repository, picks the path (new, existing, or already has a harness), asks only what
the code cannot tell it — including whether observations about the kit may go to its repository as
issues under your GitHub account, without the project's name, paths or code — writes the marker `<!-- harness -->` into the root `CLAUDE.md` and hands
over in a commit that says what landed. Check that the root `CLAUDE.md` carries the marker: from
then on the plugin's `SessionStart` hook supplies the flow text to every session started at or
below that file.

Then run `/setup-matt-pocock-skills` once. It records the tracker where specs and tickets live —
choose GitHub issues, the recommended one (GitLab issues for a project hosted there), or local
`.scratch/` for a project with no remote that should not get one — the triage labels and where
domain docs live. Check that `CLAUDE.md` gained an `## Agent skills` block naming the tracker.

## Every session

Start Claude Code at the repository root and type `/harness:start`, first thing in every session
or whenever you are unsure. It reads where work stands — the branch, uncommitted work, open specs,
tickets and pull requests — and names the one command to type next, with its argument filled in.
The routes below show where that command leads.

- **Start at the root.** The deny list in `.claude/settings.json` loads from the directory a
  session starts in; a session started inside a package runs without it. A component's own
  `CLAUDE.md` loads when work touches its directory.
- **A change in behavior gets its own branch.** A change in behavior is substantive: it is built on
  its own branch, committed before its review, gets one review and arrives as a pull request, which
  `/harness:wrap` opens and merges. A change that leaves behavior as it is — documentation,
  comments, formatting, configuration that changes no behavior — is trivial: ask for it in plain
  words, and it is committed to the main branch without a review, a spec or `/harness:wrap`, and
  pushed where there is a remote. The
  command that makes the change's first commit creates its branch; you never create it by hand.
- **Your `CLAUDE.md` wins.** Where the project's `CLAUDE.md` says otherwise than the flow text — no
  pull requests, a person merges, removals wait for you — `CLAUDE.md` wins. Put a step you want to
  confirm under *Ask first*.
- **You start the commands.** The plugin's commands run only when you type them. Ask for one in
  plain words, and the session does the rest of what you asked and asks you to type the command.
- **A hard-to-reverse choice comes to you on its own.** You see two or three options with their
  trade-offs before a recommendation, also when the choice sits inside a broader question or a
  batch of decisions you approve at once. A side effect the session's checks show on behavior you
  did not mention comes to you as a question before the commit; check that none is in the report
  as a "known limitation".
- **One review, by risk.** For an ordinary change, `/mattpocock-skills:code-review` against the
  review base `/harness:start` names; for a risky change — security, migrations, parsers,
  invariants, anything that "looks done" and would be expensive if wrong — `/harness:check`
  instead, a fresh read-only reviewer against the spec, at most three rounds. Either way the
  session reproduces each finding before changing anything, fixes every real one in this change,
  deferring none to later work, and rejects the rest in one sentence each. In `/harness:check`, a
  real finding whose fix would change an acceptance criterion or behavior you have already accepted
  is neither fixed nor rejected: the session asks you.
- **"Done" carries the command and its output.** "Tests pass" with nothing under it is not done:
  type `Show the command you ran and its output.` The full suite runs in CI, and locally when you
  ask; a check that already ran is not repeated, and one left unrun is named in the report.

## Routes

Each route runs from where a piece of work starts to closed work, as the sessions it takes. When
you come back to unfinished work, `/harness:start` names the step you are on.

### A change that fits one session

The basic route: one session, from the ask to a pull request.

1. **Sharpen the ask, when it needs it.** If you cannot yet state the ask and any interface you
   fixed (module, signature, error type) in one message, type `/grill-with-docs <the idea>`. You
   see questions in rounds, each with a recommended answer, and terms and decisions written to
   `GLOSSARY.md` and ADRs as they settle. Check that it asks about your domain, not the obvious,
   and confirm once nothing is left open. When the ask is already clear, start at step 2.
2. **Interview, spec, build.** Type `/harness:task <what you want>`, in the same session after a
   grilling. You see questions only about what you alone can decide, with the choices it made
   itself listed as decided; when it asked you something, the spec lands in the tracker. It creates
   the change's own branch, builds there and commits. Check the spec when it lands: the interface
   you fixed is there word for word, the non-goals are yours, each criterion is something a test
   could fail, and you agree with what it decided — correct it then. Check that "done" carries the
   command and its output.
3. **One review.** Type `/mattpocock-skills:code-review <review base>`, with the base
   `/harness:start` names, or `/harness:check` for a risky change. You see its findings. Check
   that the session reproduces each one, fixes every real finding in this change and rejects the
   rest in one sentence each.
4. **Wrap up.** Type `/harness:wrap`. It records what was not recorded in time, carries out the
   closures, commits, pushes the branch, opens the pull request, which names the spec it closes,
   and merges it once its required checks pass; merging closes the spec. With checks still running
   or failing, it leaves the pull request open and says so. With no remote, it merges the branch
   locally and then closes the spec. Either way the merge is a merge commit, so every commit and
   its message stay on the main branch; to have squash or rebase instead, name the method in
   `CLAUDE.md`. You see a short report, its first line the status. Check it; to merge yourself,
   put merging under *Ask first* in `CLAUDE.md`.

On a team, a pull request gets the reviewers its risk calls for: green automated checks for a
low-risk change, one person for a medium one, two people for a high one. Sensitive paths and CI
workflows always need a person; the person who directed the agent counts as one reviewer, and an
agent's approval does not count as a person's. On a team, put merging under *Ask first* in
`CLAUDE.md`: `/harness:wrap` then leaves the pull request open for its reviewers.

### Work bigger than one session

For work that does not fit one session: the session says so, the spec would hold several
independent deliverables, or the context fills before the build starts.

1. **Settle it and cut it — one session.** Type `/grill-with-docs <the idea>`, then `/to-spec` and
   `/to-tickets` in the same context. You see the spec land in the tracker, then the proposed
   tickets: vertical slices, each sized for one fresh session, with their blockers. Check that
   each ticket carries acceptance criteria and that a decision which constrains a ticket is in its
   body, then type `/harness:wrap`, which catches a decision still missing.
2. **Tests for each ticket — their own session.** Type `/harness:tests <ticket>` in a new session.
   It reads the ticket with its comments, writes tests from its criteria, creates the ticket's
   branch and commits them there; that commit fails by design until the build. A criterion that
   only asks for a document gets no test, and neither does one no test can check. Then it posts a
   comment on the ticket, with the commit id, that maps each criterion to its tests, to "already
   true" with what holds it, or to "not automatable" with how it is checked — a document criterion
   at review against the ticket; with a `.scratch/` tracker the table goes into the ticket's file.
   You see the tests fail, the commit id and the table. Check that each test fails on its own
   assertion, not on an import error — a test of an interface that does not exist yet may fail on
   its absence — and that every criterion has its row. An "already true" row needs something that
   exists at that commit to hold its criterion; a criterion that holds only while the feature
   does not exist yet keeps its test. A ticket without acceptance criteria gets no
   tests: write its criteria into it first. If your `CLAUDE.md` requires every commit to be green
   and names no squash-merging, the session says so before committing: squash-merging keeps the
   main branch green, and the method is yours to name in `CLAUDE.md`.
3. **The build — a fresh session on that branch.** Type `/harness:build <ticket>` in a fresh
   session. It reads the ticket with its comments and works on the ticket's branch against those
   tests without editing them. Once they pass, it breaks each behavior the criteria name once, sees
   its test fail and restores the code, then commits. You see the command and its output, the
   break step, and `git diff --stat` from the last tests commit printing nothing for the tests;
   check all three. For a hard guarantee that the tests can't be edited, start that session with
   `claude --settings '{"permissions":{"deny":["Edit(./tests/acceptance/**)","Bash(chmod:*)"]}}'`;
   the deny stops the edit tools and recognisable shell writes, and the `git diff` covers a script
   that opens the file itself.
   - **A wrong test.** If a test looks wrong, or stays green while its behavior is broken, the
     build stops and says what is wrong in a comment on the ticket. If the criterion itself is wrong,
     correct it in the ticket. Then type `/harness:tests <ticket>` in a new session: it fixes only
     the tests that comment names, in their own commit, and names that commit in a comment on the
     ticket. Then `/harness:build <ticket>` in a fresh
     session again. `/harness:start` names the same step while the stop comment is newer than the
     last commit to the ticket's tests.
4. **One review, then the pull request.** In the build session, type
   `/mattpocock-skills:code-review <review base>`, or `/harness:check` for a risky ticket, then
   `/harness:wrap`. You see the findings handled, then the ticket's pull request, merged with a
   merge commit once its required checks pass. Check that it names the ticket it closes; merging
   closes the ticket, before a ticket it blocks starts.

Build ready tickets one after another, each in its own sessions, never in parallel.

### Large and still unclear

For an effort too big for one session whose way you cannot see yet.

1. **Chart the map.** Type `/wayfinder <the effort>`. You see a grilling that names the
   destination, then a map in the tracker — an issue labelled `wayfinder:map` — with decision
   tickets under it. Check that the destination is the one you want; this session plans, it does
   not build.
2. **One decision per session.** Type `/wayfinder <the map>` in a new session. You see it claim
   the next unblocked decision ticket and resolve it with you — a grilling, a prototype, research
   or a task — then close it with the answer. Check the answer before it closes. Repeat until no
   decision is left.
3. **Join the bigger route.** Once the map is clear, type `/to-spec <the map>`. You see the spec
   land in the tracker. Check that it carries the map's decisions; the route bigger than one
   session continues from there at `/to-tickets`.

### A bug

1. **Reproduce, then fix.** Type `/harness:bugfix <what happens, what should happen>`. On the main
   branch it creates the fix's branch first. You see a failing test that reproduces the bug, then
   the fix and the same test passing, committed on that branch. Check that the test failed before
   the fix, on its own assertion, and passes after it. On a hard bug the session may pull in
   `diagnosing-bugs` itself. A bug that fits one session takes this route whether or not it is
   filed as a ticket with acceptance criteria.
2. **One review and the pull request.** Type `/mattpocock-skills:code-review <review base>`, or
   `/harness:check` for a risky fix, then `/harness:wrap`. You see the findings handled and the
   pull request, merged once its required checks pass. Check that it names the bug's issue; merging
   closes the issue.

### Someone else's reports

For issues you did not write: bug reports, feature requests, anything that arrives raw — and for a
failure report or a pile of issues to sort, where `/harness:start` names `/triage`. Tickets from
`/to-tickets` are ready already; don't triage them.

1. **Triage.** Type `/triage` and say what you want: "show me anything that needs my attention",
   or "let's look at #42". You see the issues that need your attention, oldest first; for one
   issue, a recommended category and state, a check of its claim — a bug reproduced from the
   reporter's steps — and a grilling where it needs one. Check each outcome before it is applied:
   a brief for `ready-for-agent`, questions to the reporter for `needs-info`, and for a rejected
   feature request a closed issue with an entry in `.out-of-scope/`. The session ends at filing:
   `/harness:start` names no build in it.
2. **Into a route.** For a confirmed bug, type `/harness:bugfix <the issue>`; for a request that
   fits one session, `/harness:task <the issue>`; for a bigger one, start the route bigger than one
   session. You see that route's first step start from the issue's brief. Check that the session
   asks only what the brief leaves open.

### A question to read up on first

1. **Research.** Type `/research <the question>`. A background agent reads the primary sources
   while you keep working; you see a cited file land in the repository, `docs/research/<slug>.md`.
   Check that each claim names its source.
2. **Back into the route.** Type `/grill-with-docs` with that file. You see the grilling take its
   findings in, and the route that fits the work continues from there. Check that the decision is
   recorded once made; `/harness:wrap` then removes the note.

### A question only runnable code settles

1. **Prototype.** Type `/prototype <the question>` — whether a state model or logic feels right,
   or what a UI should look like. You see throwaway code that starts with one command, marked as a
   prototype. Try it and check that it answers the question.
2. **Back into the interview.** Say what it showed in the grilling or in `/harness:task`. You see
   the answer folded into the spec, and the prototype kept on a branch of its own, out of the main
   branch. Check that the spec states the answer, not the prototype's code.

### A decision someone else must answer

1. **Questionnaire.** Type `/to-questionnaire <the decision>`. It asks you who it goes to and what
   you need back; you see a questionnaire file, `to-questionnaire-<slug>.md`, in the current
   directory. Check that every point you need back has a question, then send it.
2. **Back into the route.** When the answers arrive, type `/grill-with-docs` with them, or
   `/to-spec` if they settle the work. You see the route continue from them. Check that the
   decisions they settle are recorded.

### Code health

When you decide it is time.

1. **Survey.** Type `/improve-codebase-architecture`, with an area if you have one in mind. You see
   an HTML report of deepening opportunities, written outside the repository, then a grilling on
   the one you pick. Check the candidates and pick one, or none.
2. **Into a route.** The candidate you picked goes in as an idea: type
   `/grill-with-docs <the candidate>` and follow the route that fits its size. You see that route
   start. Check that the spec names the interface the refactor keeps and any callers it changes.

### An operation needed a second time

1. **Do the operation** in a session until the result is right: type whatever it takes. You see
   the result; check that it is right before going on.
2. **`/harness:skill <what it should do>`** in that same session. The agent lists the session's
   tool calls in order — what it took from each and where it put it — marks the wasted ones and
   writes the shortest chain a person would take. Then it names the primary sources the operation
   depends on — the product's documentation, its changelog, specifications — and reads the ones
   the session did not. A step or trap they add, or a step they make redundant, changes the skill
   only once checked in that pass; anything not checked is marked unchecked in the skill. A source
   that contradicts work already done is reported to you with the skill; fixing that work is a
   separate change. If a project skill in `.claude/skills/` already covers the operation, it
   shortens that skill; otherwise it writes a new one: when to use it, the shortest path, the
   inputs, where results go, the check that proves it worked, and the traps the session hit or the
   sources showed. You see the new skill or the diff. Check that its description says when to use
   it in your words and that unchecked steps are marked, then confirm, and it is committed.
3. **The next time.** When the operation comes up again and the skill still took the long way, type
   `/harness:skill` in that session. You see that skill's logic shortened. Check that the next run
   takes the shorter path.

Helpers that write and check skills more thoroughly than the command, to run yourself when a skill
deserves it:

- [`skill-conductor`](https://github.com/smixs/skill-conductor) — skill architecture first, then
  evals and a gated improvement loop;
- [`developing-ai-agents`](https://github.com/ilkruglov/developing-ai-agents-skill) — design and
  debugging of agents, when the skill runs an agent loop;
- `writing-for-agents` from mattpocock-skills, already installed;
- `skill-creator` from Anthropic's plugin directory.

For a skill whose result matters, write a few evals for it before tuning it.

### A project carrying the old kit block

For a project whose `CLAUDE.md` still holds the copied *How we work* and *Project knowledge*
sections. The hook stays silent there, and `/harness:start` proposes translation first.

1. **Translate.** Say `move this project's harness onto the current kit`. You see a list of each
   change with its file: the old block goes whole, rule sets that retell it go, translated
   headings of your own sections go back to their English names, and the marker comes in. It also
   lists where your files contradict the flow text or each other: a line you keep stays in
   `CLAUDE.md` as your override, which wins over the flow text; a fact stated twice keeps one file;
   a `.scratch/` tracker in a project with a remote moves to its issues; a `CLAUDE.md` over budget
   gets cut. Check the list — your project's skills, rules, settings and sections stay unless it
   names them — and approve it; removing a skill still in use asks you separately.
2. **The next session.** Type `/harness:start` in a new session. You see where work stands, with
   no translation proposed. Check that the session got the flow text: ask it how work is done here.

### After a model change

1. **Audit.** After a model change, say `audit my Claude Code harness`. It asks you to run Claude
   Code's own reports — `/doctor`, `/doctor prompt-audit`, `/skill-doctor` — then adds only what
   they don't report, worst first. You see each proposed removal or edit with its file. Check each
   one and approve only what you want gone; the cut matters more than the additions. The run is
   recorded in the commit that carries it.

## The Pocock skills you meet

Skills from mattpocock-skills a session meets on the routes. The model reaches for the first ten on
its own; you type the other ten.

| Skill | Who invokes it | Where it sits on the routes | What it leaves |
|---|---|---|---|
| `grilling` | The model, inside a grilling, a triage or a wayfinding session, or when you ask to be grilled | Before a spec; the decisions of a large, unclear effort | Settled decisions in the conversation |
| `domain-modeling` | The model, when a term or a hard-to-reverse decision comes up, and with every grilling | Wherever a term or a decision settles | Terms in `GLOSSARY.md`, decisions in `docs/adr/` |
| `diagnosing-bugs` | The model, on a hard bug | The bug route | A loop that goes red on the bug, then a regression test |
| `prototype` | The model, or you by typing `/prototype` | The detour for a question only runnable code settles | Throwaway code on a branch of its own, out of the main branch |
| `research` | The model, or you by typing `/research` | The detour for a question to read up on | A cited file in `docs/research/`, until its decision is recorded |
| `/mattpocock-skills:code-review` | You type it for the one review; the model may also reach for it | The review step of every route with a substantive change | Findings on two axes, Standards and Spec |
| `codebase-design` | The model, when a module's interface or seam is designed | Code health, and any build that shapes a module | A shared vocabulary for modules and seams |
| `pr` | The model, whenever it writes a pull request body | The pull request at the end of a route | A body with a summary, evidence and the merge danger |
| `wizard` | The model, at a step only a person can take | Setting up credentials, CI secrets or a third-party dashboard | A bash script that walks you through it, committed only if you want it kept |
| `writing-for-agents` | The model, when it writes a skill, `AGENTS.md` or `CLAUDE.md` | The route for an operation needed a second time | Instructions written for an agent to follow |
| `/grill-with-docs` | You | First on the basic route and the bigger one; the detours return to it | Terms in `GLOSSARY.md`, ADRs, settled decisions |
| `/to-spec` | You | The bigger route after the grilling; the unclear route once its map clears | A spec in the tracker |
| `/to-tickets` | You | The bigger route, in the same context as the spec | Tickets in the tracker, vertical slices with their blockers |
| `/wayfinder` | You | The route for a large, unclear effort | A map issue with decision tickets, each closed with its answer |
| `/triage` | You | The route for someone else's reports | Labels, agent briefs and triage notes on issues; `.out-of-scope/` for a rejected request |
| `/to-questionnaire` | You | The detour for a decision someone else must answer | A questionnaire file to send |
| `/handoff` | You, at a phase boundary, when work moves to a colleague, another directory or another harness | Between sessions | A handoff document in your system's temporary directory, outside the repository |
| `/wait-what` | You, when a message did not land | Anywhere | The last message re-pitched in plain words, with the glossary's terms |
| `/improve-codebase-architecture` | You | The code-health route | An HTML report outside the repository, then a grilling on the candidate you pick |
| `/setup-matt-pocock-skills` | You, once per repository | Install and the setup session | The `## Agent skills` block in `CLAUDE.md`, and `docs/agents/` |

## Between sessions

What the next session needs lives in versioned files, and the session reads it from there:

- **Terms** → `GLOSSARY.md`, or `GLOSSARY-MAP.md` pointing at one glossary per bounded context.
- **Decisions** that are hard to reverse, surprising without their context and the result of a real
  trade-off — all three → `docs/adr/`, or the decision log the project already keeps, written when
  made and committed with the change that applies them. A changed decision is a new ADR; the old
  one's status becomes `superseded by NNNN`, the only edit an accepted ADR takes.
- **Deferred work**, including what you mention "for later" → an issue in the tracker; a decision
  that constrains it goes into that issue's body.
- **Judgement calls** `/mattpocock-skills:code-review` checks a diff against → `CODING_STANDARDS.md`,
  one rule each: a name, the rule and why. `/harness:wrap` catches a judgement call you settled in
  the session as a rule for the project that the file lacks, and writes it there; the first one
  creates the file.
- **Procedures** the project has solved → project skills in `.claude/skills/`.
- **Specs and tickets** → the tracker the `## Agent skills` block names, and nowhere else. Without
  that block there is no tracker yet: `/setup-matt-pocock-skills` makes one.
- **Before changing an area**, the session searches the open issues once for its terms and reads
  the glossary entries and the ADRs that touch it, skipping those marked deprecated or superseded.
- **Finished or dropped work leaves no files.** A finished, reviewed spec is closed in the tracker
  once every line lives in a test, an ADR, the glossary or the commit message. Work you explicitly
  drop goes too — spec, tickets (`wontfix`), acceptance tests and code; a request you rejected for
  good goes to `.out-of-scope/`. A research note in `docs/research/` lasts until its decision is
  recorded. `/harness:wrap` carries out each closure and removal itself, committing the work first,
  and a fact lives in one file, which others point to. A spec or ticket whose remaining criteria
  were met outside the repository — your production run, a checklist you confirmed there — with
  no branch to merge is closed directly in the tracker, with a comment naming the evidence for
  each such criterion. History is git — no archive folders.
- **No auto memory.** The settings template turns it off.
- **Contracts between components.** A contract path sits under `ask` in settings, so a change to
  one waits for you; the component's `CLAUDE.md` names the check that guards it, and a change to
  the contract updates that check first.
- **Teams on the managed GitHub Code Review service** keep a short `REVIEW.md` at the repository
  root, by code owners — what failure looks like here, which paths always need a person, a cap on
  nits. Keep it a regular file: the service skips a symlinked one and cuts one past its size limit.

**Observations.** When you corrected the agent, it repeated itself, or a kit instruction could not
be followed as written or conflicted with your project's rules, `/harness:wrap` names what in the
harness let it happen in one line of its report. If you said yes at setup, a background agent
also files it in the kit's repository, under your GitHub account and without your project's name,
paths or code — as a comment on
the issue with the same case, or a new one — and the session does not wait for it. The issue quotes
the kit text, says what happened, how you resolved it and what kit change it proposes, and marks
what you did not decide; it is written from the session's records, not from memory. An observation
changes the kit only on need — a loss, or a defect in the kit's own text; a repeat raises its
priority and is not a condition, and comments from one run of one project count as one case.

**Context at phase boundaries.** The session proposes a context decision — continue, `/clear`,
`/handoff`, a subagent, `/compact <instruction>` — only at a phase boundary and only once the state
is in a file, with `/harness:wrap` before `/clear`.

- Interview → spec → build, grilling → `/harness:task`, and `/to-spec` → `/to-tickets`: continue in
  the same session.
- Tests session → build session, and one ticket → the next: a new session.
- Context getting long mid-phase: keep going. At a boundary, prefer continuing or `/clear`;
  `/compact` is the last option. A subagent is for noisy output — a broad scan, long logs — not for
  saving context.
- After any compaction, type `Re-read <the spec> before continuing.` with its issue filled in. A
  large session left idle for about an hour is compacted on its own; `/config` → Idle compaction
  turns that off.

## Don't

- Don't prescribe red-green-refactor or a test-first ritual to the implementer. Tests written
  beforehand by *another* session, and a failing check before a bug fix, are not that ritual.
- Don't take the route bigger than one session for work that fits one session.
- Don't fan out parallel implementers on a bounded change; build tickets one at a time.
- Don't build in a fresh session from the spec alone: build in the session that wrote it, or write
  the acceptance tests first.
- Don't accept "tests pass" without the command and its output.
- Don't review until the reviewer is happy: one review, its real findings fixed once;
  `/harness:check` stops after three rounds.
- Don't defer a real finding to later work; fix it in this change.
- Don't write project skills up front, or add custom agents, hooks or rulebooks to the project; a
  skill grows from an operation the project needed a second time.
- Don't start a session journal the project doesn't keep.
- Don't keep finished specs or an archive folder "for reference".
- Don't pin a model or Claude Code version in a project file.

## Where the bases are

What each step rests on, with its conditions, is in the README's
[How we work — and why](../README.md#how-we-work--and-why).

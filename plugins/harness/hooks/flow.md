Project context from the `harness` Claude Code plugin, which the owner of this project installed and set up here: how work is done in this repository when no command has been typed.

## How work is done here

- A non-trivial change starts with an interview: ask until the spec could be written, then write it where *Project knowledge* below keeps specs — what and why, acceptance criteria as checks, non-goals, scope limits, each decision the interview settled with why and what it was chosen over, and any interface the owner fixed, copied verbatim. Then build it in the same session.
- At a choice that is hard to reverse, lay out two or three options with their trade-offs before recommending one; the owner decides.
- Work that will not fit one session: say so and propose a spec, then tickets. Each ticket is built in a fresh session against acceptance tests written beforehand, in a separate session, from its criteria; the building session does not edit those tests — if one looks wrong, it says so. Large and still unclear: propose `/wayfinder` first.
- One executor at a time: no parallel fan-out on a bounded change.
- "Done" comes with the command that checks it and its output, not "tests pass".
- A test shows it can fail: break the behavior a new test checks, see it fail on its own assertion, not on an import error, then restore the code. A bug gets a failing check before the fix.
- While work is in progress, run the tests it touches. The full suite runs in exactly one place: in CI when CI runs it on the change, otherwise once locally at the end. A new CI job or a new class of slow tests (Docker, network, browser end-to-end) needs the owner's approval first.
- Context decisions — continue, `/clear`, `/handoff`, a subagent, `/compact <instruction>` — are proposed only at a phase boundary, and only once the state is in a file; `/harness:wrap` comes before `/clear`.
- One review per substantive diff: `/mattpocock-skills:code-review` against the merge-base with the main branch; `/harness:check` instead when the change touches security, migrations, parsers, invariants or anything expensive if wrong. Reproduce each finding before changing anything; fix every real one in this change, none deferred to later work, and reject the rest in one sentence each.
- A fix for something the work turned up goes where it belongs: a mechanical rule becomes a test, check or linter rule; a judgement call goes to `CODING_STANDARDS.md`; something hard to find gets a pointer where it is looked for; an operation needed a second time becomes a project skill through `/harness:skill`.
- A substantive change — one that gets a review — is built on its own branch, committed before its review, and arrives as a pull request; a trivial change is committed to the main branch without a review.

## Project knowledge

- A file is created when first needed, never empty, and describes the present; history is git, so no archive folders. Nothing is removed or closed without the owner's confirmation: `/harness:wrap` proposes it, acts only after the owner confirms, and commits the work first.
- An ADR (in `docs/adr/`, or the decision log the root `CLAUDE.md` names) records a decision that is hard to reverse, surprising without its context and the result of a real trade-off — all three. It is written when made, not at the end of the session, and committed with the change that applies it. A changed decision is a new ADR; the old one's status becomes `superseded by NNNN`, and ADRs marked deprecated or superseded are skipped.
- Deferred work becomes an issue in the tracker; a decision that constrains future work goes into the body of the issue it constrains. Before editing an area, search the open issues once for its terms.
- Specs and tickets live in the tracker the `## Agent skills` block names, and no other place holds them. GitHub issues is the recommended tracker (GitLab issues for a project hosted there); local `.scratch/<feature>/` is for a project with no remote that should not get one. Without that block there is no tracker yet: propose `/setup-matt-pocock-skills` before the first spec.
- A spec is open work. Finished and reviewed, it is closed in the tracker once every line of it lives in a test, an ADR, the glossary or the commit message. Work the owner explicitly drops goes too — "later" is not "drop" — with the acceptance tests and code built only for it.
- `CODING_STANDARDS.md` holds the judgement calls `/mattpocock-skills:code-review` checks against; `docs/research/<slug>.md` holds research for a decision still open, until that decision is recorded; `.out-of-scope/<concept>.md` holds a request the owner rejected that later work must not re-propose, and why, until the owner reverses it.

To begin, or whenever unsure what to type next: `/harness:start` — it reads where the work stands and names the one command to run.

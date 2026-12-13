---
name: start
description: "Where this session stands and the one command to type next. Run it at the start of every session, or whenever unsure."
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Bash(git status:*), Bash(git log:*), Bash(git diff:*), Bash(git branch:*), Bash(git merge-base:*), Bash(git rev-parse:*), Bash(gh issue list:*), Bash(gh issue view:*), Bash(gh pr list:*), Bash(ls:*)
---

Find out where work stands in this repository and tell me what to type next. Change nothing.

Look, in this order:
1. The root `CLAUDE.md`. If there is none, the harness is not set up: tell me to say "set up Claude
   Code harness in this project", and stop.
2. The marker: a line that is exactly `<!-- harness -->` in a `CLAUDE.md` from here up to the
   repository root. If no `CLAUDE.md` carries it, or the one that does has a heading line
   `## How we work` or `## Project knowledge` (either one is the old kit block), the project needs
   translation, and the plugin supplies no flow text here until it is done. Propose translation
   first, as *Next*: tell me to say "move this project's harness onto the current kit"; what the
   rest of this finds goes under *Then*.
3. `git status`, the current branch and its merge-base with the main branch. Uncommitted work, or a
   branch with commits the main branch lacks, means a task is in flight.
4. Open work: specs and tickets in the tracker the `## Agent skills` block in `CLAUDE.md` names,
   nowhere else, and open pull requests. With no such block there is no tracker: propose
   `/setup-matt-pocock-skills` as *Next*, before any new spec, with GitHub issues as the recommended
   tracker (GitLab issues for a project hosted there; local `.scratch/` for a project with no
   remote that should not get one). A spec or
   ticket is open while its acceptance criteria are not all covered by code and passing tests.
   Read tracker state only; change nothing.
5. The last few commits.

Answer in a few lines, in the language I write in:
- **Where you are** — the task in flight, if any, and its stage.
- **Next** — the single command to type now, with its argument filled in.
  - Under it, one optional line, only when the next step is new work: if the ask and its fixed
    interface cannot yet be stated in one message, start with `/grill-with-docs <the idea>`, then
    `/harness:task` in the same session. A recommendation, not a step; otherwise leave it out.
- **Then** — the one or two commands after it.

Two questions set the route for new work: does it resolve in conversation, and does it fit one
session? Work that leaves behavior as it is — documentation, comments, formatting, configuration
that changes no behavior — takes no route: it is asked for in plain words, done, committed to the
main branch and pushed where there is a remote.
- Resolves in conversation → an interview settles it: an ask and its fixed interface stated in one
  message → `/harness:task`; otherwise `/grill-with-docs <the idea>` first, then `/harness:task` in
  the same session. A question only a runnable answer settles (state, business logic, a UI to see)
  → `/prototype <the question>` first; what it shows goes back into the interview.
- Fits one session → `/harness:task <what you want>` (interview, a spec when the interview asked
  something, and the build in this session) → one review → `/harness:wrap`.
- Does not fit one session → `/to-spec`, then `/to-tickets`; then for each ticket
  `/harness:tests <ticket>` in its own session, then `/harness:build <ticket>` in a fresh one.
- Large and still foggy → `/wayfinder` first; once its map clears, it merges into the route above
  at `/to-spec`.

On-ramps onto those routes:
- A raw idea, not yet a task, or one I want challenged → `/grill-with-docs <the idea>` (it also
  writes terms and decisions down); then `/harness:task` in the same session to spec and build what
  was settled.
- A bug that fits one session → `/harness:bugfix <the bug>`.
- A failure report or issues to sort → `/triage`; that session ends at filing, and *Next* then
  names no build.
- A question to read up on before deciding → `/research <the question>`: a background agent leaves
  a cited file in the repo (`docs/research/<slug>.md`), and that file goes into grilling with
  `/grill-with-docs`.
- Code health, when I decide it is time → `/improve-codebase-architecture`; the candidate I pick
  goes in as an idea.
- Resuming work an earlier session left → this command: what it finds below names the step.

Route by what you found:
- Nothing in flight → the route above that fits what I want.
- A substantive change finished in this repo but not reviewed → one review:
  `/mattpocock-skills:code-review <review base>`; `/harness:check` instead when the change touches
  security, migrations, parsers, invariants or anything expensive if wrong. The review base is the
  merge-base with the main branch (`git merge-base HEAD <main branch>`), and the review reads only
  what is committed on the change's own branch. Work still in the working tree is committed there
  first; on the main branch, it moves to a branch of its own, named as `/harness:task` names one.
  Reproduce each finding before changing anything; fix every real one in this change, none
  deferred to later work, and reject the rest in one sentence each.
- A trivial change, finished → `Commit it to the main branch and push it.`, typed as is: no review
  and no `/harness:wrap`.
- Finished and reviewed → `/harness:wrap`: it opens and merges the pull request, or, with no remote,
  merges the branch locally.
- A spec whose criteria all pass and whose review (if it needs one) is done, still open with no
  pull request, or work I've explicitly dropped → `/harness:wrap`: it carries out the closures.
- An open pull request for finished work → `/harness:wrap`: it merges it once its required checks
  pass; the merge closes the spec or ticket it names, and the tickets it blocks start from a main
  branch with its code.
- A spec left half-built by an earlier session: with acceptance criteria → `/harness:tests <spec>`
  now, then `/harness:build <spec>` in a fresh session; without acceptance criteria →
  `/to-tickets <spec>`.
- Open tickets → the first unblocked one: a bug that fits one session → `/harness:bugfix <ticket>`;
  otherwise, without acceptance tests → `/harness:tests <ticket>` when it has acceptance criteria,
  and without criteria tell me they are mine to write into it first; with tests committed →
  `/harness:build <ticket>` in a fresh session, unless a comment in which `/harness:build` stopped
  on a wrong test is newer than the last commit to the ticket's tests (on a `.scratch/` ticket:
  comes after the last comment `/harness:tests` left there): then `/harness:tests <ticket>` in a
  new session, which fixes only the tests that comment names.
- A conversation that just settled work too big for one session → `/to-spec`, then `/to-tickets`,
  then `/harness:wrap` before leaving.
- An operation this session needed a second time → `/harness:skill <what it does>`.

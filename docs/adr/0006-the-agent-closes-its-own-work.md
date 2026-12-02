---
status: accepted
---

# The agent closes its own work; a change in behavior is what gets the process

Three decisions of #19, taken together because they come from one reading of the kit in use. This
ADR supersedes ADR 0005 and carries its decision, changed only where the second point says.

- **A change in behavior is substantive; a change that leaves behavior as it is is trivial.**
  A substantive change is built on its own branch, committed before its review, gets one review and
  arrives as a pull request. The command that makes the change's first commit creates its branch
  when the session is on the main branch — `/harness:task` once the spec is in the tracker, or
  before the build when there is none, `/harness:tests` before it commits the tests,
  `/harness:bugfix` before the failing test — and `/harness:build` works on its ticket's branch; a
  non-main branch already checked out is used as is, and a branch convention the project's
  `CLAUDE.md` names wins. On the ticket route each ticket has its own branch and pull request, and
  the merge closes the ticket. The review base is the merge-base with the main branch, for both
  reviews, because the review reads only committed work (ADR 0005's context). Documentation,
  comments, formatting and configuration that changes no behavior are committed to the main branch
  without a review, a spec or `/harness:wrap`, and pushed where there is a remote. `/harness:task`
  writes a spec only when its interview had to ask the owner something; otherwise the commit message
  carries what and why.
- **The agent does the tracker and `gh` work itself.** `/harness:wrap` commits, pushes, opens the
  pull request and merges it once its required checks pass, carries out closures and the removals
  of dropped work, and reports what it did; the merge closes the issues the pull request names. A
  pull request whose checks are still running or failing stays open, named in the report. A
  project that wants a person in the loop puts that step under *Ask first* in its `CLAUDE.md`,
  which wins over the flow text.
- **Observations about the kit go to the kit's repository, on opt-in.** `/harness:wrap` names an
  observation in one line of its report; where the setup recorded the owner's yes in `CLAUDE.md`,
  a background subagent files it in the kit's repository, under the owner's GitHub account and
  without the project's name, paths or code. The project-side `harness` label and
  `/harness:start`'s harness review go.

Several days of the kit in a downstream project, read from its transcripts and git: after setup,
process files grew faster than code (653 added lines against 413, the runtime +124); a three-line
manifest change carried a 7.4 KB spec, four edits of it and an empty commit to close it; the
"trivial" class had no criterion, so every new change went through `/harness:task`; each closure
and the pull request waited on a confirmation the owner gave every time; and an observation took
the owner out of a finished task for hours to change the kit. The owner decided each point.

## Considered Options

- **Keep the confirmations and shorten the texts.** Leaves the waiting, which was the cost.
- **Observations to the kit's repository for every installation.** It would publish details of
  other people's projects to a public repository without their consent.
- **Observations to the project's own tracker, as before, without confirmation.** Keeps the
  harness review inside each project, where an owner who does not maintain the kit has nothing to
  do with it.

## Consequences

- A team that needs a person to review pull requests puts merging under *Ask first*:
  `/harness:wrap` leaves the pull request open, and the kit's reviewers-by-risk practice applies.
- The light path rests on the agent classifying a change as leaving behavior as it is; a wrong
  call skips a review.
- One case does not change the kit by itself: it is a reason to look for a basis — research, a
  first-party source, established practice or a measurement — without waiting for it to recur in a
  second project. *Amended by #29, on the owner's decision; this line read that an observation
  recurring across projects is what the maintainer acts on.*
- Not measured. The basis is the owner's decision, trunk-based development for small changes
  committed to trunk directly, and the kit's rule that a single incident does not become an
  invariant.

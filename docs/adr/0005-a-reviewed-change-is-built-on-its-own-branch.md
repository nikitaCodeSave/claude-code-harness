---
status: superseded by 0006
---

# A reviewed change is built on its own branch and committed before its review

A substantive change — one that gets a review — is built on its own branch, committed before its
review, and arrives as a pull request; a trivial change is committed to the main branch without a
review. The command that makes a change's first commit creates its branch when the session is on
the main branch: `/harness:task` once the spec is in the tracker, `/harness:tests` before it commits
the tests, `/harness:bugfix` before the failing test; `/harness:build` works on its ticket's branch.
On the ticket route each ticket has its own branch and pull request, and merging it closes the
ticket. `/harness:wrap` pushes the branch and opens the pull request once the owner confirms; with
no remote it proposes merging the branch into the main branch locally.

The review ADR 0004 chose, `/mattpocock-skills:code-review`, reads `git diff <base>...HEAD` —
committed work only — and stops on an empty diff. The kit reviewed before it committed and nothing
created a branch, so on the main branch the review base, the merge-base with the main branch, was
`HEAD` itself: the review saw nothing on the one-session route, where the work was uncommitted, and
nothing on the ticket route, where `/harness:build` had committed to the main branch (#16). A branch
alone does not fix it, and neither does a commit alone: the merge-base differs from `HEAD` only once
a branch carries commits. The flow text already sent a change that went through a spec to a pull
request; no command said where its branch came from.

## Considered Options

- **Stay on the main branch, commit before the review, and take as the base the commit the work
  started from.** The least machinery, and how this repository works. But that base has to be
  found — in a later session, the parent of the first commit that references the issue — and the
  pull request the flow text names never comes.
- **Keep the order and tell the review to include uncommitted work**, as `/harness:check` does.
  It runs against the review's own text (a three-dot diff, stop on an empty one), which the kit
  does not change (#10), so it rests on the model improvising; and with nothing committed the Spec
  axis has no commit message to find the issue in.

## Consequences

- One review base everywhere, the merge-base with the main branch, for
  `/mattpocock-skills:code-review` and `/harness:check` alike.
- The Spec axis finds the spec by itself: the commit message references the issue, and for a
  `.scratch/` tracker the branch is named after the feature.
- A ticket that another one blocks closes on merge, so the blocked ticket's branch starts from a
  main branch that has the code it depends on. `/harness:wrap` does not close a GitHub or GitLab
  spec or ticket itself; the pull request names the issues it closes.
- A branch convention the project's `CLAUDE.md` names wins over the kit's `<issue>-<slug>`.
- Not measured. The basis is trunk-based development, where short-lived branches carry code review
  and CI — the basis the README already gives for the pull request.

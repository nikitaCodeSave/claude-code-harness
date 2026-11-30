---
name: wrap
description: "End of a session: what was not recorded in time, transition narrative in the changed docs, finished or dropped work closed, an observation about the harness only when one is due, and a commit with what and why, pushed as a pull request when the work is on its own branch."
disable-model-invocation: true
---

Wrap up this session's work.

1. **What was not recorded in time.** Decisions, deferred work, terms and judgement calls are
   recorded when they come up (*Project knowledge* in the flow text); this step only catches the
   ones that weren't, and names each one caught only here.
   - A decision made in this session past the ADR threshold — hard to reverse, surprising without
     its context and the result of a real trade-off — that is not in an ADR yet: write it, in
     `docs/adr/` or the decision log the project keeps. A decision that changes an earlier one is a
     new ADR, and the earlier ADR's status becomes `superseded by NNNN`. An ADR that rests on a
     research note cites it by path — git keeps the file after it goes.
   - Work this session deferred, including what I stated "for later", that is not an issue yet:
     file it in the tracker the `## Agent skills` block names; a decision that constrains it goes
     into its body.
   - A term used or settled in this session that `GLOSSARY.md` lacks: add it.
   - A judgement call I settled in this session as a rule for the project, not a fix of one place —
     a correction I made, a review finding I upheld — that `CODING_STANDARDS.md` lacks: add it as
     one citable rule, with a name, the rule and why. A mechanical rule becomes a test, check or
     linter rule instead: file it as an issue. The first such rule creates the file.
2. **Transition narrative.** Grep the markdown files this session changed for text that narrates a
   change instead of describing the present — a before and after, a "now" set against an old
   state, a date or a version in running prose — in each file's own language. Skip ADRs,
   `CHANGELOG.md` and `docs/research/`: their dates hold the history of decisions. Rewrite each hit
   to say how things are; the history is in git.
3. **Closures — propose them, don't act yet.**
   - A ticket whose acceptance tests pass, once its review (if it needs one) is done: propose
     closing it as resolved. It closes when its branch is merged (step 5), so the tickets it blocks
     start from a main branch with its code.
   - A spec whose criteria all pass, once its review (if it needs one) is done: go through it line
     by line, before the pull request. Every line must live somewhere else — a test, an ADR, the
     glossary or the commit message; write what is missing. Then propose closing the spec in the
     tracker (`.scratch/` included), the same way: closed there, not deleted.
   - Work I explicitly told you to drop — "later" is not "drop": write to an ADR only what later
     work must follow. Then propose closing its spec and tickets `wontfix` with the reason in one
     line, removing its acceptance tests, any code built only for it and glossary terms only it
     used, and setting ADRs made only for it to `deprecated`. If I rejected a request that later
     work must not re-propose, propose `.out-of-scope/<concept>.md` saying why; if I reverse such a
     rejection, propose removing that file.
   - A research note whose decision is now in an ADR or a spec: propose removing it.

   Each closure waits for my confirmation, in step 5.
4. **Observations — silent unless one is due.** This step is silent unless in this session I
   corrected you, or you repeated yourself (the same mistake, the same search twice). Then say what
   in the harness let it happen, search the open issues labelled `harness` in the tracker
   for the same case, and propose a comment on the matching issue, or, with no match, a new issue
   labelled `harness` — title in English, body in the project's language. Post it after I confirm;
   on first use, when the tracker has no `harness` label yet, create the label first.
5. **Commit.** Propose a message — what changed and why — with every file the closures remove and
   every ticket they close. After I confirm: commit the work, then carry out the closures and commit
   the removals on their own, so git keeps what was removed. A finished spec or ticket closes with
   the merge, not before:
   - On the change's own branch, with a remote, push the branch and open a pull request whose body
     names the issues it closes (`Closes #N`). A finished spec or ticket on GitHub or GitLab is not
     closed here: merging the pull request closes it.
   - With no remote (a `.scratch/` tracker), propose merging the branch into the main branch
     locally; once I confirm, merge it, then close the finished spec or ticket.
   - On the main branch — a trivial change — the commit is the end.

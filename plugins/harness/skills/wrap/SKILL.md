---
name: wrap
description: "End of a session: what was not recorded in time, transition narrative in the changed docs, finished or dropped work closed, an observation about the kit when one is due, and the commit — pushed, with the pull request opened and merged when the work is on its own branch — ending in a short report, status first."
disable-model-invocation: true
---

Wrap up this session's work. Carry out each step yourself: nothing here waits for my confirmation.
Where the root `CLAUDE.md` says otherwise — a step under *Ask first*, no pull requests, a person who
merges — it wins.

1. **What was not recorded in time.** Decisions, deferred work, terms and judgement calls are
   recorded when they come up (*Project knowledge* in the flow text); this step only catches the
   ones that weren't, and names each one caught only here. Before writing one, search for where
   that fact already lives: a fact lives in one file, and another file that needs it points there.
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
     one citable rule, with a name, the rule and why. A mechanical rule that has to hold every time
     becomes a test, check or linter rule instead: file it as an issue. The first such rule creates
     the file.
2. **Transition narrative.** Grep the markdown files this session changed for text that narrates a
   change instead of describing the present — a before and after, a "now" set against an old
   state, a date or a version in running prose — in each file's own language. Skip ADRs,
   `CHANGELOG.md` and `docs/research/`: their dates hold the history of decisions. Rewrite each hit
   to say how things are; the history is in git.
3. **Closures — carried out in step 5, once the work is committed.**
   - A ticket whose acceptance tests pass, once its review (if it needs one) is done: it closes as
     resolved when its branch is merged (step 5), so the tickets it blocks start from a main branch
     with its code.
   - A spec whose criteria all pass, once its review (if it needs one) is done: go through it line
     by line, before the pull request. Every line must live somewhere else — a test, an ADR, the
     glossary or the commit message; write what is missing. The spec closes in the tracker
     (`.scratch/` included): closed there, not deleted.
   - Work I explicitly told you to drop — "later" is not "drop": write to an ADR only what later
     work must follow. Then close its spec and tickets `wontfix` with the reason in one line, and
     remove its acceptance tests, any code built only for it and glossary terms only it used; set
     ADRs made only for it to `deprecated`. If I rejected a request that later work must not
     re-propose, write `.out-of-scope/<concept>.md` saying why; if I reverse such a rejection,
     remove that file.
   - A research note whose decision is now in an ADR or a spec: remove it.
4. **Observations — silent unless one is due.** This step is silent unless in this session I
   corrected you, you repeated yourself (the same mistake, the same search twice), or a kit
   instruction could not be followed as written or conflicted with the project's rules. Then name,
   in one line of the report, what in the harness let it happen. Where the root `CLAUDE.md` says
   harness observations go to the kit's repository — that line is my consent to file there, though
   the repository is not mine — also hand the case to a background subagent and go on without
   waiting for it: it searches the open issues of
   `nikitaCodeSave/claude-code-harness` on GitHub for the same case and comments on the match, or
   opens a new issue, in English, under my GitHub account, without the project's name, paths, code
   or anything personal. Its body has four sections: *Kit text* — the kit's instruction quoted, with
   its path in the kit; *What happened*; *How the owner resolved it*, with the alternatives rejected
   and why; and *Proposed kit change*. Anything I did not decide is marked "not decided by the
   owner". Write the subagent's brief from this session's records — the spec, the ticket, commit
   messages, committed files — and give it their text, not a summary from memory.
5. **Commit and report.** Commit the work with a message — what changed and why — naming every
   file the closures remove and every ticket they close; then carry out the closures and commit
   the removals on their own, so git keeps what was removed. A finished spec or ticket closes with
   the merge, not before; with its remaining criteria met outside the repository and no branch to
   merge, close it directly, with a comment naming what shows each is met. Merge with a merge
   commit, so every commit and its message stay on the main branch; where `CLAUDE.md` names another
   merge method, such as squash or rebase, that method wins:
   - On the change's own branch, with a remote, push the branch, open a pull request whose body
     names the issues it closes (`Closes #N`), and merge it once its required checks pass; with
     checks still running or failing, or merging under *Ask first*, leave it open and say so in the
     report. A finished spec or ticket on GitHub or GitLab is not closed directly: merging the pull
     request closes it.
   - With no remote (a `.scratch/` tracker), merge the branch into the main branch locally, as a
     merge commit (`--no-ff`), then close the finished spec or ticket.
   - On the main branch — a trivial change — the commit, pushed where there is a remote, is the
     end.

   End with a report of a few lines, the first one the status: what is committed, pushed, merged
   and closed, and what is left.

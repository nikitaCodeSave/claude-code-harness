---
name: build
description: "Build a ticket or spec in a fresh session against acceptance tests committed earlier, which stay untouched; a wrong test stops the build with a comment on the ticket."
argument-hint: "<ticket or spec>"
disable-model-invocation: true
---

Build what $ARGUMENTS describes; read it together with its comments. Its acceptance tests, committed
in an earlier session, are the agreed check and are read-only for you: do not edit them. Done means
they pass; report the command and its output.

Make the code work for every valid input, not only for the tests: no test data in it, and no branch
or behavior that exists only for them.

Work on its branch, the one its acceptance tests were committed on; switch to it if this session is
elsewhere.

Once the tests pass, and before you commit, break each behavior the criteria name, once, in the code
you wrote: see its test fail on its own assertion, then restore the code.

If a test looks wrong, or stays green while the behavior it checks is broken, stop and write why as
a comment on $ARGUMENTS (in the ticket's file, for a `.scratch/` tracker): the test, the criterion it
checks and what is wrong. Do not work around it. Tell me the next step: `/harness:tests $ARGUMENTS`
in a new session fixes only the tests your comment names, and a criterion that is itself wrong is
mine to correct in $ARGUMENTS first.

At the end, show the tests were left untouched: run `git diff --stat <the last commit /harness:tests
made> -- <their directory>` and show that it prints nothing. That commit is the newest tests commit
the comments on $ARGUMENTS name: the table's, or a later fix's. Commit the build on that branch. If
$ARGUMENTS is a ticket, say that it closes when its branch is merged, through the pull request
`/harness:wrap` opens and merges or, with no remote, the local merge it makes — an open ticket keeps
the tickets it blocks waiting.

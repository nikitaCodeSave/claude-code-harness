---
name: tests
description: "Acceptance tests first, in their own session: turn a ticket's or spec's criteria into tests that fail for now, commit them for the build and map each criterion on the ticket; or fix only the tests a stopped build named."
argument-hint: "<ticket or spec>"
disable-model-invocation: true
---

Read $ARGUMENTS together with its comments. If it has no acceptance criteria, write no tests, say so
and stop — never invent them. For a spec from `/to-spec`, name `/to-tickets`: it splits the spec
into tickets, and each ticket comes back here. For a ticket, say its criteria are mine to write
into it first.

If its acceptance tests are already committed and a comment in which `/harness:build` stopped on a
wrong test is newer than the last commit to those tests — on a `.scratch/` ticket, whose comments
carry no time, one that comes after the last comment `/harness:tests` left there — this session is
the fix: on their branch, fix only the tests that comment names. Take expected values from the
criteria as $ARGUMENTS states them now; where the comment shows a criterion itself is wrong and
$ARGUMENTS still states it, stop instead: correcting the criterion is mine. Run the fixed tests,
report the command and its output, commit only the fixed tests in their own commit and give me its
id. Then post a comment on $ARGUMENTS (in the ticket's file, for a `.scratch/` tracker) that names
the fix commit and the tests it fixed. The build runs again in a fresh session:
`/harness:build $ARGUMENTS`. Nothing below applies to a fix.

Otherwise turn every acceptance criterion into tests under tests/acceptance/<slug>/, except one no
test can check, exercising only the public interface it names. Take expected values from it, not
from the code. A criterion that only asks for a document to be written or updated gets no test: such
a test checks a word, not the decision, and breaks once the ticket is done. Do not implement the
feature: these tests should fail for now. Report the command you ran and its output.

Then look at how they fail. Each test must fail on its own assertion, not on an import error or a
broken fixture; rewrite any that doesn't. A test of an interface that does not exist yet may fail on
an assertion that the interface exists; the build shows that the rest can fail. A test that already
passes means its criterion is already true only if something that exists at this commit holds it —
its row in the table below says so, instead of keeping a test that cannot fail; one that passes only
because the feature does not exist yet stays. If `CLAUDE.md` names another place for acceptance
tests, use it.

Once the tests are written, and before you commit them, create the branch for $ARGUMENTS if this
session is on the main branch: `<issue>-<slug>` (`<feature>` for a `.scratch/` tracker), unless `CLAUDE.md`
names a branch convention, which wins. A non-main branch already checked out is used as is. The
tests commit fails by design until the build. Where `CLAUDE.md` requires every commit to be green and
names no squash-merging, tell me before you commit that this commit breaks that rule and that
squash-merging the branch keeps the main branch green. Do not edit `CLAUDE.md` for it. Then commit
the tests on their own and give me the commit id.

Then post a comment on $ARGUMENTS, with that commit id, that maps each acceptance criterion to one
row: its tests; "already true: <what holds it>"; or "not automatable: <how it is checked>", which for
a criterion that only asks for a document is "not automatable: checked at review against the
ticket". For a `.scratch/` tracker, write the table into the ticket's file. The build runs in a
fresh session, on that branch: `/harness:build $ARGUMENTS`.

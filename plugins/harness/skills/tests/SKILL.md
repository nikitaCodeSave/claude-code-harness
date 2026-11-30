---
name: tests
description: "Acceptance tests first, in their own session: turn a ticket's or spec's criteria into tests that fail for now, and commit them for the build."
argument-hint: "<ticket or spec>"
disable-model-invocation: true
---

Read $ARGUMENTS. If it has no acceptance criteria, write no tests, say so and stop — never invent
them. For a spec from `/to-spec`, name `/to-tickets`: it splits the spec into tickets, and each
ticket comes back here. For a ticket, say its criteria are mine to write into it first.

Otherwise turn every acceptance criterion into tests under tests/acceptance/<slug>/,
exercising only the public interface it names. Take expected values from it, not from the code. Do
not implement the feature: these tests should fail for now. Report the command you ran and its
output.

Then look at how they fail. Each test must fail on its own assertion, not on an import error or a
broken fixture; rewrite any that doesn't. A test that already passes means its criterion is already
true at this commit — say so instead of keeping a test that cannot fail. If `CLAUDE.md` names
another place for acceptance tests, use it.

Once the tests are written, and before you commit them, create the branch for $ARGUMENTS if this
session is on the main branch: `<issue>-<slug>` (`<feature>` for a `.scratch/` tracker), unless `CLAUDE.md`
names a branch convention, which wins. A non-main branch already checked out is used as is. Then
commit the tests on their own and give me the commit id. The build runs in a fresh session, on that
branch: `/harness:build $ARGUMENTS`.

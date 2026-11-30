---
name: bugfix
description: "Fix a bug the safe way: reproduce it with a failing test first, then fix it and show the same test passing."
argument-hint: "<the bug: what happens, what should happen>"
disable-model-invocation: true
---

$ARGUMENTS

If this session is on the main branch, create the fix's branch before you reproduce the bug:
`<issue>-<slug>` (`<feature>` for a `.scratch/` tracker, the slug alone for a bug with no issue),
unless `CLAUDE.md` names a branch convention, which wins. A non-main branch already checked out is
used as is.

Reproduce this with a failing test first and show it failing; then fix it and show the same test
passing. Commit the fix on the branch, with a message that references the bug's issue if it has
one.

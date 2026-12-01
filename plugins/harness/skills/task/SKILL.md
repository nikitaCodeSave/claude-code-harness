---
name: task
description: "Start a new change: an interview, a spec when the interview asked something, then the build in this same session; done comes with the command and its output."
argument-hint: "<what you want, and any interface you already fixed>"
disable-model-invocation: true
---

$ARGUMENTS

Interview me until you could write the spec, asking only what I alone can decide: a choice that is
cheap to reverse, make yourself and record as decided, with why — in the spec, or in the commit
message when there is none. If the interview asked me
something, write the spec to the tracker the `## Agent skills` block in `CLAUDE.md` names. The spec
says what and why (acceptance criteria as checkable statements, non-goals), not how. Copy any
interface my request fixes (module paths, signatures, error classes) into it verbatim. If it asked
nothing, there is no spec, and the commit message carries what and why. Create the change's branch
if this session is on the main branch: once the spec is in the tracker, or before the build when
there is none. Then build it. Done means the spec's criteria, or the request, are covered by a check
you ran; report the command and its output. Then commit the build on that branch, with a message
that references the spec's issue when there is one.

A request that leaves behavior as it is — documentation, comments, formatting, configuration that
changes no behavior — is a trivial change: make it, commit it to the main branch and push it where
there is a remote, with no interview, spec or branch.

Name the branch `<issue>-<slug>` (`<slug>` with no spec, `<feature>` for a `.scratch/` tracker),
unless `CLAUDE.md` names a branch convention, which wins. A non-main branch already checked out is
used as is.

If `CLAUDE.md` has no `## Agent skills` block, there is no tracker yet: propose
`/setup-matt-pocock-skills` before writing the spec. If this conversation already settled parts of
it — a grilling, a discussion — don't ask those again; ask only what the spec still needs. If the
request above is empty, start by asking what I want.

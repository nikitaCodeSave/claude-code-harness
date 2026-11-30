---
status: accepted
---

# One review for an ordinary change, in every project: `/mattpocock-skills:code-review`

A substantive diff gets one review, the same in every project with the kit:
`/mattpocock-skills:code-review` against the merge-base with the main branch, and `/harness:check`
instead when the change touches security, migrations, parsers, invariants or anything expensive if
wrong. The review no longer depends on whether the project has a `CODING_STANDARDS.md`: that file
only adds the project's own judgement calls on top of the review's baseline. `/harness:wrap` is the
file's author of last resort — it catches a judgement call the owner settled in the session that
the file lacks — because in mattpocock-skills only `/retro` proposes the file, and the kit keeps
`/retro` out of its routes.

The fork this replaces sent a project without the file to the built-in `/code-review`, a hunt for
correctness bugs and broken `CLAUDE.md` rules, and a project with it to Pocock's review, which runs
a Standards axis (a fixed baseline of Fowler smells plus every standards file the repository keeps)
and a Spec axis (the diff against the issue its commits reference). So two projects with the kit got
reviews that looked for different things, chosen by a file most projects do not have yet, and the
README records the choice as not measured. The owner wants one review standard across projects.

## Considered Options

- **Keep the fork; add only `/harness:wrap` as the file's writer.** Projects would converge as
  their files grow, but until a project settles its first judgement call its review differs from
  every other project's, and the reason for the fork was never measured.
- **Ship a `CODING_STANDARDS.md` template that setup lays into every project.** One text, but a
  copy in someone else's repository does not follow kit updates — the drift the `SessionStart`
  hook exists to avoid (ADR 0001) — and its rules would be the kit's, not settled by the project:
  against "no rulebooks copied into it" and "created when the first one is settled, never empty".

## Consequences

- The ordinary review is not a bug hunt. Correctness rests on the acceptance tests and on
  `/harness:check` for a risky change; Pocock's Spec axis checks the diff against its issue, which
  ADR 0003 puts in the tracker.
- The review depends on mattpocock-skills, which the kit already requires for the tracker.
- `CODING_STANDARDS.md` is still created when the first judgement call is settled and never empty;
  its existence no longer decides the route. Each rule in it is one citable entry, since the
  Standards axis cites every finding by file and rule.
- Not measured, like the fork it replaces; the README's *How we work — and why* says so.

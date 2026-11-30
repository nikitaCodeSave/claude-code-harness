---
status: accepted
---

# Specs live only in the tracker, including the one `/harness:task` writes

Every spec — the one `/harness:task` writes as well as the one `/to-spec` publishes — lives in the
tracker the project's `## Agent skills` block names, and nowhere else. GitHub issues are the
recommended tracker; local `.scratch/` is for a project with no remote that should not get one; a
project without the block runs `/setup-matt-pocock-skills` before its first spec. This removes the
one exception ADR 0002 kept, a `specs/<slug>.md` file from `/harness:task`, which left the flow
text, the glossary and the manual saying "only the tracker" while the command, `/harness:start` and
`/harness:wrap` handled a file.

## Considered Options

- **Keep the file exception and make every document name it.** It kept `/harness:task`'s prompt
  verbatim. But the measurement behind that prompt (the lab's `pipeline-ab`, full acceptance in 8 of
  9 runs) ran without a tracker and varied the interview and the same-session build, not where the
  spec lands; no eval checks the location. Keeping it meant two kinds of place for one kind of
  thing.

## Consequences

- `/harness:task`'s prompt changes in where the spec goes and in nothing else; that change is not
  re-measured.
- `/harness:start` and `/harness:wrap` read and close specs only in the tracker. A spec an earlier
  version left under `specs/` is finished or moved to the tracker before updating; the commands
  carry no backward compatibility for it.

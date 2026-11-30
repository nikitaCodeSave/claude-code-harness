---
status: superseded by 0003
---

# Specs and tickets live in the tracker, with no file fallback

A spec and its tickets live in the tracker the project's `## Agent skills` block names — GitHub or
GitLab issues, or mattpocock-skills' local `.scratch/<feature>/` — and nowhere else. A project
without the block has no tracker yet: the flow text and `/harness:start` propose
`/setup-matt-pocock-skills` before the first spec. Without one named home, sessions improvise: in
the execution gate (#8), with no block, every spec went to `docs/specs/`, where `/harness:start`
would not look. Spec #2 had already dropped the 3.x fallback of spec and ticket files under
`specs/`; the owner standardised on the tracker in the wrap of #9.

## Considered Options

- **A spec file under `specs/` as the fallback when no tracker is named.** It is what
  `/harness:task`'s measured prompt writes, but it brings back the file tracker #2 removed, and a project would keep
  specs in two kinds of place.

## Consequences

- One exception stays on purpose: `/harness:task`'s measured prompt still writes a spec file under
  `specs/` when `CLAUDE.md` names no place for specs, because #2 keeps that prompt as measured.
  `/harness:start` reads such a file, and `/harness:wrap` removes it once the spec is closed.
- Documents keep one name each: `docs/adr/` or the decision log the root `CLAUDE.md` names,
  `docs/research/<slug>.md`, `.out-of-scope/<concept>.md`, `CODING_STANDARDS.md`, `GLOSSARY.md`.

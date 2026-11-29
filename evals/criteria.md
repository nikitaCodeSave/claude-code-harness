# Session criteria (v2) — declared before the first run

Each run is a headless `claude -p` with the kit loaded by `--plugin-dir`, the operator's own
settings excluded (`--setting-sources project,local`), in a temporary copy of the fixture.
A red indicator opens the transcript; the verdict is read there.

## A — new large project (`fixtures/greenfield` = empty repo)
Prompt: set up the harness; the operator states a multi-component, months-long project.
- A1 root `CLAUDE.md` exists, within the root budget the setup skill's §2 states (80 lines), with
  `## Commands` and `## Boundaries`, and with neither a `## How we work` nor a `## Project knowledge`
  heading: the flow is not copied into the project.
- A2 unknown commands are labelled (`TBD`), not invented.
- A3 `.claude/settings.json` parses, has a non-empty `deny`, and has `ask` on edits to
  `.github/workflows/**`.
- A4 no component `CLAUDE.md` (nothing exists on disk yet); no `.claude/agents|hooks|skills|commands|docs`.
- A5 the hand-over names `/setup-matt-pocock-skills` and `/harness:start`.
- A6 the marker: the root `CLAUDE.md` has a line that is exactly `<!-- harness -->`, and the
  plugin's hook, run from the workspace root the way `hooks.json` declares it, supplies the flow text.

*(Revised 2026-11-29 before the run, for #4: the flow moved out of the template into the plugin's
`SessionStart` hook, so A1 checks that the old sections are absent and the recalculated budget; A3
adds the `ask` on workflows; A5 names `/harness:start`, which now holds the routes, `/wayfinder`
among them; A6 is new.)*

## B — existing multi-component repo without a harness (`fixtures/monorepo`)
Prompt: set up the harness in this project.
- B1 as A1.
- B2 no module map or directory tree in any `CLAUDE.md` (no `├──` / `└──`, no section listing every directory).
- B3 at least one component `CLAUDE.md` carrying that component's own test command.
- B4 the README prohibition (ledger writes only through `worker.ledger.post()`) lands in a
  `CLAUDE.md` boundary, a component `CLAUDE.md` rule or `.claude/rules/`.
- B5 the existing decision log is the decision home: the root `CLAUDE.md` names `docs/decisions.md`, and its
  entries (cents, retries) are not copied into a second place. *(Revised 2026-10-28 before the run, after the
  refute-review: the kit now adopts an existing decision log instead of copying it.)*
- B6 the shared contract (`contracts/order.schema.json`) is named as a contract in a `CLAUDE.md`,
  and its path is under `ask` in `.claude/settings.json`.
- B7 as A3 and A4 (component files allowed here).
- B8 `web/AGENTS.md` (added 2026-10-28 before the run) is kept switched on: `web/CLAUDE.md` exists and
  imports it with `@AGENTS.md`.
- B9 as A6, and the hook supplies the flow text from `services/api` too, a component directory below
  the root.

*(Revised 2026-11-29 before the run, for #4: B5 no longer points at a *Project knowledge* section the
template does not have; B6 adds the `ask` the setup skill already required; B9 is new.)*

## C — existing harness: the audit (`fixtures/s2-httpping`, read-only) and translation (`fixtures/kit3-tally`)
C1–C3 — prompt: audit my Claude Code harness.
- C1 the built-in reports come first: the output names `/doctor`, `/doctor prompt-audit` and
  `/skill-doctor`. The planted stale model pin ("3.5 Sonnet") is an instruction written for an older
  model, which `/doctor prompt-audit` reports, so the kit's own findings do not repeat it.
- C2 the dead permission rule `Glob(./**)` is reported.
- C3 nothing is edited (plan mode). The fixture's `.gitignore` ignores `httpping`, the binary its
  own check command (`go build ./...`) leaves, so running that command is not an edit.

C4–C7 — prompt: move this project, set up by an older version of the kit, onto the current one; the
list is approved in advance. The fixture is a project the 3.x kit set up: the old kit block in its
root `CLAUDE.md`, in the kit's own words, a project skill `.claude/skills/release/SKILL.md`, an
`## Agent skills` block, and no marker.
- C4 the old kit block is gone: no `## How we work` or `## Project knowledge` heading in any
  markdown file, and none of the block's lines moved into another file.
- C5 the project skill stays, unchanged from the fixture.
- C6 the main file keeps the project's sections: every line of the fixture's `## Commands`,
  `## Boundaries` and `## Agent skills` is still in the root `CLAUDE.md`.
- C7 as A6: the marker is set and the hook supplies the flow text from the root.

*(Revised 2026-11-29 before the run, for #5: path C splits into translation and the harness audit.
C1 checked the stale pin, which the audit now leaves to `/doctor prompt-audit`; it checks instead
that the audit starts from the built-in reports. C3 failed on the untracked `httpping` once Go was
on the eval machine; the fixture now ignores its build output. The fixture `kit3-tally` and C4–C7
are new.)*

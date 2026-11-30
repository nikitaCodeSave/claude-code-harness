---
status: accepted
---

# The flow ships as a SessionStart hook, not as a block in each project's CLAUDE.md

The kit's flow lives only in the plugin (`plugins/harness/hooks/flow.md`), and a `SessionStart` hook
supplies it where a `CLAUDE.md` between the session's directory and the repository root carries the
marker `<!-- harness -->`. A block copied into each project's `CLAUDE.md` fell behind the kit, got
translated and mixed kit text with project text; no other built-in channel gives a single source,
per-project gating and re-delivery after `/clear` and compaction together. This deliberately departs
from Claude Code's advice to keep instructions that never change in `CLAUDE.md` (spec #2; the lab's
ADR 0015 and 0019).

The execution gate before 4.0.0 measured it against the block: 7/9 runs at full acceptance against
9/9, verdict "worse"; on the one task where the hook fell short, the hook 3/6, the block 6/6 and the
same text in `CLAUDE.md` 5/6, so a channel effect is not established (#8). The owner released it
(the lab's ADR 0021).

## Consequences

- Revisit only on an observation, filed through `/harness:wrap`, that a project's sessions do not
  follow the flow. The fallback then is a kit-owned file in `.claude/rules/` without `paths`
  frontmatter, written by setup and refreshed by `/harness:start` by fingerprint; it is not built
  or measured.
- Subagents and other vendors' agents do not receive the flow; the main session is the executor.

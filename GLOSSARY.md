# Glossary

**Marker**:
A line that is exactly `<!-- harness -->` in a `CLAUDE.md` between the session's directory and the repository root. It is what the plugin's `SessionStart` hook looks for before it supplies the **flow text**.

**Flow text**:
The text the plugin's `SessionStart` hook supplies to a session, `plugins/harness/hooks/flow.md`: how work is done when no command was typed, ending with the pointer to `/harness:start`.
_Avoid_: hook text, flow block

**Tracker**:
Where a project's specs and tickets live: the place its `## Agent skills` block names — GitHub or GitLab issues, or local files under `.scratch/<feature>/`. Without that block a project has no tracker until `/setup-matt-pocock-skills` makes one; nothing else holds specs or tickets.
_Avoid_: backlog

**Route**:
A path from a starting situation — an idea, a bug, someone else's report, a large effort still unclear — to closed work, laid out as the sessions it takes and the commands typed in each.

**Substantive change**:
A change that gets a review — `/mattpocock-skills:code-review`, or `/harness:check` for a risky one. It is built on its own branch, committed before its review and arrives as a pull request; a trivial change is committed to the main branch without a review. The flow text's non-trivial change is the same class.

**Old kit block**:
The *How we work* and *Project knowledge* sections in a project's `CLAUDE.md`, recognised by those two headings: a copy of what the **flow text** supplies.
_Avoid_: copied kit block, the block

**Translation**:
Moving a project onto the kit by removing only what the kit supplies itself, the **old kit block** first, and setting the **marker**, once the owner approves the list. One of path C's two operations in the setup skill; the project's own harness stays.
_Avoid_: migration, upgrade

**Harness audit**:
The other operation of path C, run only on request: it starts from Claude Code's built-in reports (`/doctor`, `/doctor prompt-audit`, `/skill-doctor`), adds only what they do not report, and removes only what the owner approves.

**Harness review**:
What `/harness:start` proposes when nothing is in flight and an open issue labelled `harness` has at least one comment, so the same observation came up twice. Each fix goes through `/harness:task` with that issue. It comes when observations accumulate, not on a schedule, and it is not the **harness audit**.
_Avoid_: periodic review

**Transition narrative**:
Text in a document that narrates a change instead of describing the present: a before and after, a "now" set against an old state, a date or a version in running prose. `/harness:wrap` greps the markdown a session changed for it and skips ADRs, `CHANGELOG.md` and `docs/research/`, whose dates hold the history of decisions.
_Avoid_: history phrasing

**Observation**:
A case from a session where the owner corrected the agent or the agent repeated itself, filed by `/harness:wrap` after the owner confirms: as a comment on the open issue labelled `harness` with the same case, or as a new one. Two cases on one issue are what lets `/harness:start` propose a **harness review**.

**Execution gate**:
The one-time check, run in the maintainer's lab before the release that moved the **flow text** from the **old kit block** into the hook, that the flow text supplied by the hook is followed, not only delivered: the lab's measured flow scenario ran with the hook instead of the block, and the result was compared with the block's. Later releases do not repeat it.

**Judgement call**:
A rule a reviewer has to read and weigh, because no test, check or linter can enforce it. It goes to `CODING_STANDARDS.md`, the file `/mattpocock-skills:code-review` checks a diff against; a rule a check can enforce becomes that check instead.

**Trajectory**:
The tool calls a session made for an operation, in order: the tool, its input, what was taken from its result and where it went. `/harness:skill` writes the shortest chain from it, then checks that chain against the operation's **primary sources**.

**Primary source**:
A source that owns the facts an operation depends on — the product's documentation, its changelog, its specifications — not a secondary write-up of them, and not the path a session happened to take. `/harness:skill` reads the ones the session did not open; what they add enters the skill only once checked in that pass, and otherwise is marked unchecked there.

**Basis**:
What a line of the **flow text**, a template or a command rests on: a measurement, a first-party source, published research or an established practice. The bases, with their conditions and a note where the lab has not measured a line, live in the README's *How we work — and why* and in the CHANGELOG, never in the manual or in shipped text; the manual links to them once.

**Detour**:
A **route** that leaves another for one question and returns to it with the answer: a question to read up on first (`/research`), one only runnable code settles (`/prototype`), a decision someone else must answer (`/to-questionnaire`).

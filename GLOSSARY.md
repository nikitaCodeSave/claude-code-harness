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
A change in behavior. It is built on its own branch, committed before its review, gets one review — `/mattpocock-skills:code-review`, or `/harness:check` for a risky one — and arrives as a pull request, which `/harness:wrap` opens and merges. The flow text's non-trivial change is the same class.

**Trivial change**:
A change that leaves behavior as it is: documentation, comments, formatting, configuration that changes no behavior. It is committed to the main branch without a review, a spec or `/harness:wrap`, and pushed where there is a remote.
_Avoid_: small change, minor change

**Old kit block**:
The *How we work* and *Project knowledge* sections in a project's `CLAUDE.md`, recognised by those two headings: a copy of what the **flow text** supplies.
_Avoid_: copied kit block, the block

**Translation**:
Moving a project onto the kit, once the owner approves the list: removing what the kit supplies itself, the **old kit block** first, setting the **marker**, and making the project's own files agree with the **flow text** and with each other — a fact in one file, a contradicting line kept as the project's override or removed. One of path C's two operations in the setup skill; what the project's own harness says stays its own.
_Avoid_: migration, upgrade

**Harness audit**:
The other operation of path C, run only on request: it starts from Claude Code's built-in reports (`/doctor`, `/doctor prompt-audit`, `/skill-doctor`), adds only what they do not report, and removes only what the owner approves.

**Transition narrative**:
Text in a document that narrates a change instead of describing the present: a before and after, a "now" set against an old state, a date or a version in running prose. `/harness:wrap` greps the markdown a session changed for it and skips ADRs, `CHANGELOG.md` and `docs/research/`, whose dates hold the history of decisions.
_Avoid_: history phrasing

**Observation**:
A case from a session where the owner corrected the agent, the agent repeated itself, or a kit instruction could not be followed as written or conflicted with the project's rules. `/harness:wrap` names it in one line of its report and, where the project's `CLAUDE.md` says harness observations go to the kit's repository, hands it to a background subagent that files it there, under the owner's GitHub account and without the project's name, paths or code: a comment on the open issue with the same case, or a new one. It leads to an edit of the kit only on **need**, and the line is then written with a **basis**. An independent case is another project or materially different conditions; comments from one run of one project are one case, and a repeat raises priority without being a threshold.

**Need**:
What makes an **observation** a reason to edit the kit: a loss — the owner's correction, redone work, a false result — or a defect in the kit's own text, two of its texts contradicting each other or one that is wrong. A case the agent settled sensibly and reported is not one.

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

# Glossary

**Marker**:
A line that is exactly `<!-- harness -->` in a `CLAUDE.md` between the session's directory and the repository root. It is what the plugin's `SessionStart` hook looks for before it supplies the **flow text**.
_Avoid_: harness tag, kit flag

**Flow text**:
The text the plugin's `SessionStart` hook supplies to a session, `plugins/harness/hooks/flow.md`: how work is done when no command was typed, ending with the pointer to `/harness:start`.
_Avoid_: hook text, flow block

**Old kit block**:
The *How we work* and *Project knowledge* sections that the 3.x root template copied into each project's `CLAUDE.md`, recognised by those two headings.
_Avoid_: copied kit block, old copied block, the block

**Translation**:
Moving a project onto the current kit by removing only what the kit now supplies, the **old kit block** first, and setting the **marker**, once the owner approves the list. One of path C's two operations in the setup skill; the project's own harness stays.
_Avoid_: migration, upgrade

**Harness audit**:
The other operation of path C, run only on request: it starts from Claude Code's built-in reports (`/doctor`, `/doctor prompt-audit`, `/skill-doctor`), adds only what they do not report, and removes only what the owner approves.
_Avoid_: audit mode

**Harness review**:
What `/harness:start` proposes when nothing is in flight and an open issue labelled `harness` has at least one comment, so the same observation came up twice. Each fix goes through `/harness:task` with that issue. It comes when observations accumulate, not on a schedule, and it is not the **harness audit**.
_Avoid_: periodic review

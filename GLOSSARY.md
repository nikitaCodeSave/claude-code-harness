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
Moving a project onto the current kit by removing only what the kit now supplies, the **old kit block** first, once the owner approves the list.
_Avoid_: migration, upgrade

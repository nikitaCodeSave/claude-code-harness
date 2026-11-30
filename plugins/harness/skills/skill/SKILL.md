---
name: skill
description: "When an operation is needed a second time: write it as a project skill in .claude/skills/, or shorten the project skill that covers it, from this session's tool calls and the operation's primary sources, each step checked or marked unchecked."
argument-hint: "<what the skill should do>"
disable-model-invocation: true
---

An operation this session needed a second time becomes a project skill, so the next session does it
directly: $ARGUMENTS

1. **Trajectory and sources.** List, in order, the tool calls this session made for it: the tool,
   its input, what you took from its result and where you put it. Mark the unnecessary calls, a
   start from the wrong tool, repeated checks and detours, then write the shortest chain a person
   who knows this system would take. Then name the primary sources the operation depends on — the
   product's documentation, its changelog, specifications — and read the ones this session did not.
   A step or trap they add, or a step they make redundant, changes the skill only once checked in
   this pass; otherwise mark it unchecked there. Where a source contradicts work the project has
   already done, tell me with the skill; fixing that work is a separate change, not part of this
   pass.
2. **Shorten or write.** If a project skill in `.claude/skills/` already covers the operation,
   shorten it: change its logic where it let this session take the long way — the starting tool,
   the order, what to read first, when to stop. Otherwise write `.claude/skills/<name>/SKILL.md`,
   committed with the project, so every teammate's session has it:
   - **Description:** when to use it, in the words a person would use to ask for it, and what it
     does. The agent picks skills by description alone.
   - **Body:** the shortest chain — which tools in which order, the inputs it needs, where each
     result goes, the check that proves it worked, and the traps this session hit or its sources
     showed.
   - **Who calls it:** leave it model-invoked when the agent should reach for it on its own; add
     `disable-model-invocation: true` when it has side effects only a person should trigger.

   Either way, write the logic that avoids each trap, not a pile of examples, and no rule for a
   single slip.

One pass: show me the new skill or the diff to the existing one, and commit it when I confirm.

---
name: agent-instructions
description: "Method for writing and reviewing agent-instruction text (harness contracts, methodology, conventions): which kind a rule is and keeping kinds apart, which rules to add, consistency checks, and which review findings block."
---

# Agent instructions

## I1. Kinds of agent instructions

### Which kind a rule is

- Harness contract = rule fixing who acts, when, on which target, and with which authority: roles, task routing, lifecycle, gates, handoffs, finalization.
- Methodology = rule guiding how a role performs its work, including how it analyzes evidence and makes decisions.
- The contract for a plan, report or other artifact defines which results it contains and how they are presented.
- Convention = project, team, or host fact or preference: naming, formats, tools, environment recipes, external sources.
- Hook or script that enforces or injects a rule -> it has that rule's kind.

### How kinds share files

- A file holds rules of one kind.
- Rule needing a rule of another kind -> reference it by locator; do not restate it.

## I2. Writing a change

### What to read before editing

- Before editing, read every file the change touches in full.
- Before renaming or removing a `§` id or quoted subsection title, establish every reference to it in every instruction set that may cite it.
- Before renaming or replacing a term, or giving it a new meaning, establish every use of it in every instruction set.
- Apply `orch:normative-writing` to every changed line.
- Changed line that does not fit `orch:normative-writing` -> reword the line; never weaken or propose weakening `orch:normative-writing` to fit it.

### Which rules to add

- Add a rule only for a behavior the user requested or a model misbehavior observed in a session.
- Edge case of a requested behavior that the user's request does not name and no recorded session shows a model handling wrongly -> no rule.
- Prefer removing or merging a rule over adding an exception.
- Rule routing a finding -> key it on the recipient's classification of that finding, not on the form of the reviewer's report.
- Step for a case the reading agent decides correctly from its context -> no rule.
- Before removing or weakening a rule, establish from version history why it was introduced and from recorded sessions whether it changed agent behavior.
- Shortened rule that guarded a real failure -> keep the guard as a hook or script check.
- Explicit line loading a skill stays operative when the skill's description matches the same work.
- Do not add examples to rules; reword a rule whose meaning needs one.
- Rule provenance (the session where the failure was observed) -> commit message or memory, not rule text.

### How to write methodology

- Methodology term another role or a harness contract acts on -> define it exactly, as a classification.
- Other methodology -> state each failure pattern observed in a recorded session as a `pattern -> handling` rule.
- Other methodology -> no exhaustive `qualifies when` or `reject when` lists.
- Methodology case no pattern covers -> left to the reading model's judgment.

### How a rule gets followed

- Revise the affected rules until they read unambiguously in context and their most natural execution produces the intended behavior.
- Choose how much to revise by weighing how the proposed revision helps or hinders that goal.
- Rule that requires the reading agent to recall a condition while it produces something else -> express the rule in the shape of what the agent produces at that step, or remove it.
- Rule whose most natural execution still produces the observed failure -> change the shape of the action or artifact.
- Handoff contract that lets the sender restate technical questions, solutions or findings in its own words -> make the handoff pass sources and findings by locator, and leave the questions to the receiver.

### What to check before review

- Check the change against every I3 blocking case.
- Changed `*.toml` or shell script -> the edit needs a syntax check.

## I3. Reviewing a change

- Blocking finding qualifies when any:
  - two rules give conflicting instructions for the same condition
  - an instruction set uses a term the change renamed or replaced where the new term applies
  - a use of a term the change gave a new meaning does not fit that meaning
  - a rule moved between files binds other roles than before the move, and the user did not ask to change whom it binds
  - a changed line violates `orch:normative-writing`
  - a reference points at a missing section, subsection title, file, or role
  - the change does not produce the behavior the user requested, in a case the user's request names or a recorded session shows a model handling wrongly
  - the change removes or weakens a rule the user did not ask to change
  - a changed rule has two admissible readings that lead to different actions, with both readings and their actions stated in the finding
  - a changed rule in a file that several scenarios reach reads wrongly for a scenario that reaches it
  - a change to how rules are written (form, grouping, reading conventions) gives an affected rule an admissible reading it did not have before
  - work is routed to a role that does not own it, or a required handoff is missing
  - a changed rule is of another kind than the rest of its file, or restates a rule of another kind
  - a changed rule filtering which items an artifact holds leaves the rule reviewing that artifact blind to a missing item or to an item the filter excludes
- Finding whose correction adds a rule for an edge case of a requested behavior that the user's request does not name and no recorded session shows a model handling wrongly -> optional, whatever blocking case it matches.
- Otherwise -> optional.

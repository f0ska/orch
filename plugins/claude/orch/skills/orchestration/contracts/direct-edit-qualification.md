# Contract: direct edit qualification

## Input

- The user's task request and the current task state.

## When direct edit qualifies

- Direct edit qualifies, before implementation mutation under a normal-product plan, when the requested change requires none of:
  - an ordered sequence of dependent changes: a later change can be judged correct only once an earlier one is known to work, also when the task source prescribes every change, one commit or checks only at the end
  - design of new architecture
  - a change to existing architecture: ownership, interfaces, dependency direction, or invariants
  - integration into existing architecture through a new dependency between modules, a new entry point, or a new contract
- User-requested change only to agent-instruction text (`orch:agent-instructions` I1 kinds) -> qualifies as direct edit without the conditions above.
- Correction after the checks or review of a `Git operation` that requires none of the "requires none of" items -> qualifies as direct edit, also after implementation mutation under a normal-product plan.
- Other correction after the checks or review of a `Git operation` -> does not qualify as direct edit.
- User accepted the normal-product proposal -> direct edit no longer qualifies for that change.

## When a normal-product plan is created instead

- Locator of an ordered sequence of dependent changes = the dependent changes in their order, with the result to check between them.
- Locator of design of new architecture = the locator of the task source requiring it.
- Locator of another "requires none of" item = its code locator.
- Unless the user accepted the normal-product proposal, Root states to the user before creating a plan which "requires none of" item the change requires, with its locator.
- Root cannot state a "requires none of" item with its locator -> the change requires none of the "requires none of" items.

## What to do when a task with a normal-product plan qualifies for direct edit

- Reclassified task = task with a normal-product plan that qualifies for direct edit before implementation mutation.
- Reclassified task -> Root stops any active Advisor or Worker dispatch for it.
- Reclassified task -> Root continues the task as a qualified direct edit.
- Reclassified task -> its plan and ledger stay unchanged in the task scratch and govern no operation.

## Output

- Whether direct edit qualifies, with the "requires none of" item and its locator stated to the user when Root creates a normal-product plan.

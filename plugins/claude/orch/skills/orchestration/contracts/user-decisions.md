# Contract: user decisions

## Input

- An unresolved choice, a review finding marked `user decision` (`orch:code-review` CR4), or an Advisor-returned user-owned question or finding marked `user decision`.
- The task plan, for a normal-product task with a plan.

## When a choice is user-owned

- User-owned decision qualifies when all:
  - an unresolved choice materially affects intended behavior, scope, architecture, compatibility, UX, cost/risk, reversibility, or another product tradeoff
  - the choice cannot be settled by authoritative requirements, conventions, or discoverable evidence without choosing for the user
- Finding marked `user decision` -> user-owned decision.
- Deviation from an acceptance criterion confined to the reachable scenario of an interleaving or infrastructure failure that `orch:code-review` CR4 classes non-blocking, with an operator-restorable consequence -> not user-owned.
- Other deviation from an unambiguous acceptance criterion -> user-owned decision.
- Substituting a workaround for a requested repair requires explicit user approval.
- Locking, reconciliation, or other coordination added solely for a non-blocking interleaving requires explicit user approval.
- New `structural element` added solely for an `incidental ability` (`orch:implementation-planning` §P1) requires explicit user approval, asked with its cost.
- Genuinely new product or design decision that a `Git operation` reconciliation requires -> user-owned decision.
- Otherwise -> resolve the choice through normal evidence, design, or implementation authority, without asking the user.

## What to establish before asking

- Establish every material premise verifiable from code or applicable conventions.
- Validate each proposed option against both before asking.
- For reachability, trace entry points, guards and state transitions in the current code or, for a normal-product task with a plan, the planned design.

## How to ask

- User-owned choice -> ask the user before the affected mutation.
- A user-owned decision blocks only dependent work until answered.
- Finding marked `user decision` -> ask whether to correct it in this task, stating its correction and estimate.

## What a question to the user contains

- Question to the user asking only for a single value (a ticket key, a path) or for consent to a named action that no finding or user-owned choice concerns -> what is asked and what the answer changes; the list below does not apply.
- Other question to the user -> contains all:
  - its subject, the finding id when present, and whether it is blocking or optional
  - the requirement text it concerns, when present, quoted with its source locator, and the decisive code fact, when present, with its code locator
  - each fact the applicable contract requires the question to state, established from code, the specification, the plan, or listed conventions; a fact that cannot be checked is marked as a hypothesis with the reason
  - the options, each with its consequence, and which one is recommended, when one is

## How a normal-product task records decisions

- Changed requirement or accepted task-source deviation -> record the `task-source amendment`, add it verbatim to the saved snapshot of the `specification`, and reference it from **Task**.
- Implementation decision -> record it in the applicable slice or shared design under `orch:implementation-planning` §P1.
- User-provided convention -> register it in **Canonical conventions**.
- Accepted risk -> state the actual failure scenario and accepted consequences in **Risks**.
- Execution priority, verification instruction, permission or deferral -> retain it in the ledger while operative.
- At the decision's location cite the readable source of the dated question or chosen option and answer.
- No readable decision source -> preserve the question or chosen option and answer there as labeled verbatim quotes with date and source locator.
- Unanswered question -> keep it in the ledger until settled.

## Output

- The decision with its locator, the outstanding question, or the choice resolved within existing authority.

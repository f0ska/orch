# Contract: plan intake

## Input

- The user's task request, its `specification` and linked sources, and decision-bearing observations.
- The task scratch (`orch:agent-boundaries` "Harness scratch").

## Which artifacts exist

- Every normal-product task has exactly one operative plan at `plan.md` in its task scratch.
- Root creates the plan before first implementation mutation.
- The plan is the authoritative current implementation contract.
- Design and final review derive requirements from the task source under their respective contracts.
- The plan follows the schema of skill `orch:implementation-planning` §P1.
- Task conventions are the **Canonical conventions** section plus the contents of convention files listed there.
- Root owns plan creation and acceptance, faithful intake of requirements and evidence, and **Canonical conventions** mutation.

## How Root gathers task evidence

- Use the same readable task-source snapshots for planning and review, including each `task-source amendment`.
- Reference available sources by path and scope in the plan.
- Identify inaccessible or missing evidence and how it limits the decision.

## What a design-ready skeleton carries

- Use the current worktree unless a separate task worktree was explicitly selected.
- Bind the worktree, sources, scope, conventions, risks and settled decisions under `orch:implementation-planning` §P1.
- Unless the user accepted the normal-product proposal, include the stated "requires none of" item and its locator in **Task**.
- Root projects only source-fixed technical decisions, except a Root design.
- `specification` clarified under a spec-clarification draft -> cite the spec-owner answers with their draft and answer locators.
- Unresolved `design-input.md` points from spec clarification -> record in the ledger with their draft locator and, when published, their publication locator.

## How completeness enters the plan

- For completeness-sensitive work, apply `orch:completeness` §§C1–C2 to establish the assignment under `orch:implementation-planning` §P1.
- Unsettled population, target/non-target disposition or primary accounting predicate -> unresolved assignment.

## Output

- The design-ready skeleton at `plan.md` and any outstanding questions in the task ledger.

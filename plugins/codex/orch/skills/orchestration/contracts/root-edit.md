# Contract: root edit

## Input

- The user messages requesting the edit.
- The edited worktree.

## What Root may change

- Completeness-sensitive edit -> Root applies `orch:completeness` §§C1–C2 before editing and §C3 during the edit.
- Root changes and stages only the requested change's write surface.
- Root works without canonical plan, slices, ledger, Advisor, or product assurance.
- Edit outside an in-progress `Git operation` -> Root does not run its `agent-runnable` gates itself; they go to the Verifier.

## When to propose the normal-product lifecycle

- Decisions no artifact records accumulate, or the work starts growing beyond the original request -> propose the normal-product lifecycle to the user and continue the edit until the user accepts.

## Output

- The staged edit.

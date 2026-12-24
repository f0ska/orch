# Contract: integration

## Input

- The writers active or planned in the task worktrees, with their write scopes and resource claims.

## When writers may run concurrently

- Concurrent writers qualify when required prerequisites and resource isolation are established, including no overlap between their write scopes (Worker: its assigned slices' modules; other writer: its authorized write surface) and no shared mutable/exclusive resources.
- Otherwise -> serialize the conflicting units.
- Separate worktrees/indexes/refs and shared content-addressed Git objects are not resource conflicts by themselves.
- Worktree isolation qualifies only for concrete independent Git/worktree state, stable focused-check views, or deterministic per-writer attribution.
- Worktree isolation isolates only the resources it actually separates.

## Who owns the index and implementation

- Same-worktree index mutation has one active owner.
- While Verifier runs in a worktree, other agents do not mutate its implementation or index.
- While Verifier runs in a worktree, the Verifier owns the file changes its checks make.

## Who may change the index and when

- Root may perform or delegate authorized stage, unstage, and selective index-only changes.
- Unrelated index-only changes require explicit user authorization.
- Root index-only mutation requires no active merge/rebase/cherry-pick/revert sequencer or unresolved-index state.
- For Root index-only mutation, sequencer/conflict acknowledgement needs separate explicit authority.
- Index operations preserve working-tree content and do not authorize implementation editing, commit, destructive changes, or scope expansion.

## How concurrent output is integrated

- Unexpected overlap, stale prerequisite, or semantic incompatibility ends the independence assumption.
- Root may perform only mechanical integration of isolated output.

## Output

- The concurrency or serialization decision, and the integrated staged state or the conflict that ended independence.

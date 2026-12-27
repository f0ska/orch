# Contract: ledger

## Input

- The task scratch (`orch:agent-boundaries` "Harness scratch") and the task's current authority, recovery, evidence, and obligation state.

## Which ledger is the task's

- Each task has one current-state ledger at `ledger.md` in its task scratch.
- Ledger filename is discovery-only.
- Ledger header identity owns the ledger.

## How the ledger is re-entered

- Re-entry qualifies when all:
  - one ledger identity matches task id + task statement
  - no positively known current-session fact contradicts that ledger identity
- Missing/omitted in-memory state is not contradiction.
- Otherwise -> a contradicted/unreadable/unparseable ledger identity is foreign.
- Foreign ledger -> leave it untouched beyond identity inspection.
- Foreign ledger -> use a distinguishing suffix with a foreign-file note.
- Multiple matching identities -> stop for resolution.

## What the ledger holds

- Update the ledger on material phase, authority, recovery, evidence, or obligation changes.
- In the ledger, retain current state, not progress-only transitions, transcripts, copied conventions, or event history.
- Ledger retains:
  - current phase of a normal-product task: planning, implementation, or acceptance
  - current obligations/next authorized action
  - accepted-plan path/state
  - active assignments/findings/gate obligations
  - the stop-loss line of each correction
  - resource claims
  - active probe recovery
  - current `staged-state READY` identity when applicable
  - `committed_task_target`
  - semantic-review applicability
- Stale `staged-state READY` -> clear it from the ledger.
- Active assignment state retains owner, slice identity, authorized scope, live blocker/remaining work, and pending mutation/runtime owner.
- Remove fixed/disproved findings, but keep the stop-loss line of each correction made.
- Each open question identifies its owner and the work it blocks, if any.

## How `committed_task_target` changes

- `committed_task_target` = ordered finite list of exact current-history commit OIDs attributed to this task.
- Before the first such commit, `committed_task_target` = `none`.
- `committed_task_target` changes only from unambiguous current-history evidence.
- Missing unambiguous current-history evidence for `committed_task_target` -> stop before the next task commit or committed-target-dependent review.
- Successful task commit -> atomically append its OID to `committed_task_target` and clear the consumed `staged-state READY` (`ready_head`, `ready_tree`), before any later task work or completion decision.

## Output

- The updated ledger, or the identity conflict that stops the task.

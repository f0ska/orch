# Contract: worker dispatch

## Input

- The accepted plan, the assigned slices, the task ledger, and the plan-selected worktree.
- For a correction: the supported finding, its accepted correction, and its remediation ceiling.

## What bounds an assignment

- Delegated bounded implementation or remediation -> `orch:worker`.
- Implementation dispatch is bounded by the accepted plan, assignment identity, and the assigned slices' boundaries.
- A factual/remediation delta absent from canonical state may supplement the assignment only when bounded/self-contained and preserved as exact literal evidence.
- Absence/completeness claims follow `orch:completeness`.
- Protect unrelated user changes.
- Unrelated user changes inside an assigned slice's modules require established authority before mutation, not mandatory Root adoption or staging.

## When to continue an assignment or start fresh

- Unfinished Worker work may continue in the same assignment after a blocker, interruption, or bounded omission when accepted design, slice boundary, and authority remain valid.
- Substantive or architectural correction -> fresh Worker with the accepted correction ceiling and bounded slice authority.

## When remediation proceeds without Root re-entry

- Supported defect/already-authorized remediation may proceed from matching RED to GREEN without Root re-entry when current slice authority + bounded remediation delta fix all:
  - the expected failure
  - intended behavior
  - slice boundary
  - authority
- Stop before further implementation mutation when any:
  - failure to reproduce
  - materially different mechanism
  - ambiguity in intended behavior
  - slice-boundary crossing or new authority
  - changed design/risk
  - required Root/user judgment

## When progression halts

- Worker slice-boundary STOP -> Root checks which accepted slice, if any, authorizes the change.
- Worker slice-boundary STOP -> Root neither widens the slice boundary nor edits the design itself.

## Output

- The Worker's staged output and report, or its STOP with the observed state and blocker.

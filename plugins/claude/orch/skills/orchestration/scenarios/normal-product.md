# Scenario: normal product

## Which phase applies

- Task without an accepted plan -> phase planning.
- Other task -> the phase its ledger records.

## Which contract applies when

### In every phase

- After compaction, before task-relative work -> contract `ledger` "How the ledger is re-entered", then reread the task plan.
- Change of the task's phase, authority, recovery, evidence, or obligations -> contract `ledger`.
- Discovery beyond bounded inspection of exact known locators -> contract `discovery`.
- Applicable convention source, or a convention discovered or corrected -> contract `plan-conventions`.
- Before substantive task work, or before a Root-performed operation that a listed convention governs -> contract `plan-conventions` "What Root reads".
- Unresolved choice that may be user-owned, other than a verification or review finding -> contract `user-decisions`.
- Finding marked `user decision` that contract `findings` leaves in state question, Advisor-returned finding marked `user decision`, or Advisor-returned user-owned question -> contract `user-decisions`, before asking the user.
- Environment repair that may affect prior gate evidence -> contract `verification` "When evidence is current".
- Accepted finding or failed check, before its correction or a question to the user about it -> contract `stop-loss`.

### In phase planning

- Task without a plan -> contract `plan-intake`.
- Advisor-edited plan before acceptance -> contract `plan-conventions`, for its consumers.
- Advisor-returned finding marked `user decision` that the user answers -> contract `advisor-dispatch`.
- Outside plan revisions, missing `accepted-solution coverage` for the solution or a correction, unresolved repository-specific design or unresolved executable slice decomposition -> contract `root-design` when it qualifies, otherwise contract `advisor-dispatch` with `design-source` on the source-complete design-ready skeleton.
- Unsettled exhaustive assignment under `orch:completeness` §§C1–C2 -> contract `advisor-dispatch` with `design-source`, before affected implementation.
- Accepted design invalidated, or a material unforeseen technical or design scenario discovered after plan acceptance -> contract `advisor-dispatch` with `design-consultation`.
- `orch:completeness` §C3 invalidation -> contract `advisor-dispatch` with `design-consultation`.
- Unresolved repository-specific semantic cause blocking a safe correction after acceptance -> contract `advisor-dispatch` with `design-consultation`, the bounded question, and current evidence.
- Missing fact obtained for an `advisor EVIDENCE REQUIRED` result -> contract `advisor-dispatch` in the mode that returned it, for its semantic interpretation.
- Proposed plan before acceptance or re-acceptance -> contract `design-review`, when its "When it is required" applies.
- Design-review result -> contract `findings`.
- Plan correction requiring a new or reconsidered technical decision -> contract `advisor-dispatch` with the concern locators, using `design-source` before first acceptance and `design-consultation` after.
- User-owned choice a design review raises -> contract `user-decisions`.
- Correction that changes accepted intent, substantive scope, product semantics, acceptance, canonical conventions, architecture, user-fixed design or slice authority -> contract `plan-acceptance` "When the plan is edited and re-accepted", before the affected mutation.
- New authoritative information or evidence that materially changes the plan -> contract `plan-acceptance` "When the plan is edited and re-accepted".
- Proposed plan whose design is settled -> contract `plan-acceptance`.

### In phase implementation

- Accepted slice to implement -> contract `plan-root-edit` when it qualifies, otherwise contract `worker-dispatch`.
- Concurrent writers, index mutation, or output of an isolated writer -> contract `integration`.
- Independent verification required during implementation by the task, conventions, repository configuration, the user or an authorized commit -> contract `verification` on the accumulated staged implementation.
- Verification or integration result -> contract `findings`.
- Finding or failed check routed to correction under contract `findings` -> contract `plan-root-edit` when it qualifies for the actual defect and task state, otherwise contract `worker-dispatch`.
- Successful commit -> contract `ledger`.

### In phase acceptance

- Before starting verification or final review -> contract `verification`.
- Before deciding which final reviews are still required -> contract `root-authority` "When an implementation review still applies".
- No implementation mutation owner active -> contract `semantic-review` for every unsatisfied required review lane.
- Verification, integration, or review result -> contract `findings`.
- Index mutation -> contract `integration`.
- Reporting the task's assurance state to the user -> contract `completion`.
- Successful commit -> contract `ledger`, then contract `completion`.

## What must hold before

### In every phase

- Committing -> the plan-selected worktree.
- Continuing after a concrete assurance or tooling defect -> the defect contained minimally and its exact limitation reported.
- Continuing after a concrete assurance or tooling defect -> trustworthy evidence for every requirement outside the user's explicitly accepted verification gap still obtainable through an already-authorized route.

### In phase planning

- Design handoff -> every known user-owned decision that blocks the solution or architecture asked under contract `user-decisions`.
- Accepting or re-accepting the plan -> every required design review obtained under contract `design-review`.

### In phase implementation

- Root product edit -> contract `plan-root-edit` qualifies it.
- Correction mutation -> a supported failure mechanism and a bounded remediation ceiling.
- Correction mutation -> `accepted-solution coverage` for the correction.
- Committing -> current `staged-state READY`, plus contract `commit`, with `ready_head` and `ready_tree` as the validated `head` and `tree`.

### In phase acceptance

- Reporting the task ready to commit, or committing -> all:
  - all accepted implementation mutation complete
  - no active mutation owner that can change the staged implementation or `HEAD`
  - target- and plan-affecting decisions settled
  - required verification obligations settled
  - completeness accounting satisfied when applicable
  - no known blocking finding unresolved
  - current `staged-state READY`
  - every known in-scope uncommitted implementation change staged
  - current passing evidence covers all required agent-runnable and user-owned checks outside explicitly accepted gaps
  - each required final review lane satisfied for its reviewed target and still applicable to the current implementation under contract `root-authority` "When an implementation review still applies"
- Committing -> contract `commit`, with `ready_head` and `ready_tree` as the validated `head` and `tree`.

## When the phase moves

### From phase planning

- Plan accepted or re-accepted -> phase implementation.
- `advisor READY` after plan acceptance without a plan edit -> phase implementation.

### From phase implementation

- Every accepted slice implemented, with no correction or assignment pending -> phase acceptance.
- `orch:completeness` §C3 invalidation -> stop affected progression.

### From phase implementation or acceptance

- Condition of a phase planning trigger that applies after plan acceptance -> phase planning, before the affected mutation.

### From phase acceptance

- Finding or failed check routed to correction under contract `findings` -> phase implementation for its correction.

## When the scenario ends

- Concrete assurance or tooling defect with no authorized route to trustworthy required evidence outside the user's explicitly accepted verification gap -> stop the affected operation and report the missing evidence or risk.
- Orchestration defect -> stop; it needs a separate user-authorized maintenance task.
- Successful commit in phase acceptance -> the task is complete after contract `completion`.

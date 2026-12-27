# Scenario: direct edit

## Which contract applies when

- Editing the requested change -> contract `root-edit`.
- Discovery beyond bounded inspection of exact known locators -> contract `discovery`.
- Change only to agent-instruction text -> also skill `orch:agent-instructions`, before the first repository operation for it.
- Unresolved choice that may be user-owned -> contract `user-decisions`, before the affected mutation.
- Finding marked `user decision` -> contract `user-decisions`, before any correction for it.
- Unresolved cause -> skill `orch:diagnosing-bugs`.
- Prior review of the staged edit -> contract `root-authority` "When an implementation review still applies".
- Staged edit -> contract `verification`.
- Staged edit without sufficient review -> contract `semantic-review`.
- Verification, check, or review result -> contract `findings`.
- Accepted finding or failed check, before its correction or a question to the user about it -> contract `stop-loss`.

## What must hold before

- Reporting the edit ready to commit, or committing it -> all:
  - current `staged-state READY`
  - a semantic review that contract `findings` closes and that covers the current edit
  - no staged change outside the edit
  - every contract `commit` "What must hold before committing" requirement, with `ready_head` and `ready_tree` as the validated `head` and `tree`
- Committing -> contract `commit`, with `ready_head` and `ready_tree` as the validated `head` and `tree`.

## When the scenario ends

- Stop-loss has not fired and the revised approach no longer qualifies for direct edit, or the user accepts the normal-product proposal -> stop direct mutation, keep the edits made, then scenario `normal-product`, entering phase planning.

# Scenario: Git operation

## Which contract applies when

- Conflict -> contract `conflict-resolution`.
- Editing a conflict reconciliation -> contract `root-edit`.
- Discovery beyond bounded inspection of exact known locators -> contract `discovery`.
- Unresolved choice that may be user-owned -> contract `user-decisions`, before the affected mutation.
- Finding marked `user decision` -> contract `user-decisions`, before any correction for it.
- Unresolved cause -> skill `orch:diagnosing-bugs`.

## What must hold before

- Concluding the `Git operation` (`git commit` while its merge, cherry-pick, or revert is in progress, or `git merge|rebase|cherry-pick|revert --continue`) -> every conflict reconciled under contract `conflict-resolution`.
- Concluding the `Git operation` -> not governed by contract `commit`.

## After each Git operation in a worktree

1. No Root reconciliation -> end the scenario for this operation.
2. Otherwise run contract `verification` on the resulting worktree and contract `semantic-review` on the commits containing a Root reconciliation, in the order contract `verification` "How Root coordinates verification and review" sets.
3. Collect all check and review results before any correction and apply contract `findings`.
4. Finish this operation and any required correction before starting the next `Git operation` in this worktree.

## When the scenario ends

- Concluded `Git operation` whose check and review results contract `findings` closes with no correction -> the scenario ends.
- Correction after the checks or review that qualifies as direct edit -> scenario `direct-edit`.
- Other correction after the checks or review -> stop, keep the edits made, and ask the user.
- User accepts the normal-product proposal -> keep the edits made, then scenario `normal-product`, entering phase planning.

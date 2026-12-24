---
name: resolving-merge-conflicts
description: Reconcile conflicting changes against base, both sides and established intent, and select focused validation.
---

# Resolving Merge Conflicts

## Process

1. **Establish the conflict context.**
   - Inspect the active merge/rebase/cherry-pick/revert state, conflicted paths, and relevant base/ours/theirs/history/task evidence needed to understand the existing intents.
   - Conflicted-path list -> take it from `git diff --name-only --diff-filter=U`, never from truncated command output.
   - Follow only a short dependent factual trail inside the localized conflict component/surface.
   - If material intent is missing, identify the exact evidence need instead of launching a generic investigation or full-repository reread.
2. **Reconcile existing intent.**
   - Edit the conflicted paths to preserve both intents where compatible and choose the mechanically/semantically necessary reconciliation when existing requirements/design already settle it.
   - Reconciliation -> no refactor, extraction, or rename beyond what the conflict requires.
   - Hunk resolved by taking one side's content -> read the other side's commits touching that hunk (`git log <merge-base>..<other side> -- <path>`) and keep each change of theirs the result needs.
3. **Expose genuinely new decisions.**
   - If the intents are materially incompatible and existing requirements/design do not decide the result, or reconciliation would introduce a new product/architecture decision, identify the exact unresolved decision and do not guess.
4. **Check risk sites on suspicion.**
   - Auto-merged path changed on both sides, a side changing a signature or contract the other side uses, or a site known in advance from notes or the user -> read that site in the result.
   - Otherwise -> do not reread auto-merged content.
5. **Validate proportionately.**
   - Choose targeted checks that could expose a reconciliation defect in the affected behavior, syntax or types.

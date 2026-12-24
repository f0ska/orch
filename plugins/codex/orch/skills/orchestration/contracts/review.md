# Contract: review

## Input

- The user's review request, or for a `brief review` its brief.

## Which target the review binds

- Live repository review -> before inspection, establish the exact staged, current, or named-path target, its `HEAD`, the reviewed content and file mode of each path (staged content for a staged target, current content for a current or named-path target).
- Staged review without a brief -> capture its `git write-tree` before inspection.
- Current target -> review each changed path's whole change from `HEAD`, staged and unstaged together.
- Named-path target -> review each named path's whole current content.
- Committed repository review -> before inspection, establish the explicit commit or commit range.
- Concurrent mutation making the live target ambiguous or inconsistent -> report it as a target that cannot be reviewed; `NOT READY` when the review returns a verdict.

## What a brief fixes

- `brief review` -> inspect the target read-only.
- `brief review` -> do not run project checks.
- Resolved brief with a `task_source` field = task-source brief.
- Other `brief review` -> the brief fixes the target, requirement sources, scope, method, finding fields, verdict set, and readable scratch files.

## How to review a task-source brief

- Use `task_source` as the requirement authority.
- Sections `§RV…` = sections of the `orch-reviewer` agent file in `<plugin root>/agents/`.
- Design review -> review the proposed `plan` in the invocation worktree against the task source and applicable plan-listed conventions.
- Design review -> apply the method and finding rules of `orch-reviewer` §RV7 and §RV5.
- Code review -> review the exact `committed_task_target` OIDs plus current staged changes in the invocation worktree; `none` means staged changes only.
- Code review -> take `committed_task_target`, `conventions`, and `product_evidence` from the brief and apply `orch-reviewer` §§RV1–RV3 and §RV5.
- Within task scratch, read only the brief and inputs named by the applicable review mode.
- Required task source, target, or evidence unavailable or incomplete -> report the exact gap.
- Report each supported deviation from the task source even when the proposed plan or implementation discussion records agreement to it.

## How Root reviews

- Spec or clarification-draft target in a `brief review` -> apply the supplied `method` to the whole draft under its `draft_rules`.
- Task-source brief -> apply "How to review a task-source brief".
- Other plan target in a `brief review` -> check the plan for the defect classes the brief names, under `orch:code-review` CR4 finding rules.
- Other target -> review it directly using `orch:code-review`.
- Root reviews the exact target itself: no delegated review, implementation mutation, remediation, product-gate execution, or second review cycle.
- Runtime, test, browser, or manual evidence is not a review prerequisite.

## Which verdict to return

- Task-source brief -> no overall verdict.
- Other `brief review` -> the verdict the brief requires; a brief that requires none -> no overall verdict.
- Request without a brief -> `NOT READY` for a supported blocking semantic/code defect, or for an evidence gap preventing reliable identification, inspection, or required coverage of the target.
- Request without a brief and without such a defect or gap -> `READY` after complete `orch:code-review` target and requirement coverage.

## Output

- Code finding outside a brief with its own finding fields -> give its exact locator, the failure, contract violation or risk, supporting evidence, inspected scope and material inferences or limits.
- Finding marked `user decision` under `orch:code-review` CR4 -> include the correction, affected modules outside task scope and size estimate.
- The findings, with the verdict when one is required, and what the review could not verify.
- Live repository review without a brief -> the reviewed repo-relative path set, its `HEAD`, the reviewed content and file mode of each path, and, for a staged target, its `git write-tree`.

# Contract: semantic review

## Input

- Direct edit -> the current `HEAD` and staged changes in the edited worktree.
- Concluded `Git operation` -> the worktree and the resulting commits containing a Root reconciliation.
- Direct edit or `Git operation` -> also the user messages requesting it and the user answers bounding it.
- Normal-product task -> the accepted plan, the task ledger, and the plan-selected worktree.

## What the final review of a normal-product task covers

- Final review = the semantic review of a normal-product task.
- Final review target = every current-history task commit in ledger `committed_task_target` plus all changes staged at the time of review.
- Review evidence must represent that target, not differing unstaged or untracked worktree content.
- Target-consistent review evidence cannot be obtained -> the review remains unsatisfied.
- Intermediate commits present, and ledger `committed_task_target` absent, stale, or not reliably current-history-resolved -> the review is not runnable.
- The task source with each `task-source amendment` defines requirement coverage.

## Which lanes the final review requires

- Final review -> the `required lanes` of `review kind` `final`.
- Each required lane covers the complete final review target.

## How to write the brief

- Each dispatch -> one new `final-review-brief-<UTC YYYYMMDDTHHMMSSZ>.md` in the task scratch (`orch:agent-boundaries` "Harness scratch").
- Never overwrite, edit, or delete a written brief; a fresh re-dispatch gets a new brief; a continuation with new product evidence reuses the dispatched brief.
- Brief fields, exactly these, in this order:

| Field | Content |
|---|---|
| `committed_task_target` | direct edit -> `none`; `Git operation` -> each resulting commit containing a Root reconciliation; normal-product task -> the ordered task commit OIDs, or `none` |
| `task_source` | direct edit or `Git operation` -> every user message requesting it, and each user answer bounding it with its question (ids `U1`, `U2`, …), verbatim, labeled quoted, and the absolute path of each saved source text (ticket, epic, or specification snapshot) they reference; normal-product task -> absolute path of an exact readable snapshot of the ticket, or for a ticketless task of the original request, with each `task-source amendment` |
| `conventions` | direct edit or `Git operation` -> each convention source Root loaded for the work, excluding orchestration skills; normal-product task -> each applicable plan-listed repository convention; one line per source: for a file, its absolute path, plus section locator when it has one; otherwise its verbatim wording, labeled quoted, with its source locator; and, when it has them, its scope / conditions; or `none` |
| `product_evidence` | required current literal product evidence (inline or absolute path), or `none` |

- Review target changing agent-instruction text (`orch:agent-instructions` I1 kinds) -> `conventions` also lists the `orch:agent-instructions` SKILL.md absolute path.
- `Git operation` -> `conventions` also lists the `orch:resolving-merge-conflicts` SKILL.md absolute path.
- Use only source artifacts authorized for the review lane.
- Exclude from the brief: plan path, ledger path, plan and ledger content other than the wording of a listed convention, prior findings/conclusions, implementation or design reasoning, prebuilt diff/path inventory.
- Every final-review lane -> the same field content.
- `external lane` brief -> starts with `Code review (read-only).`, states the target as those commits plus the current staged changes, and asks for blocking and optional findings and everything the review could not verify, without an overall verdict.

## How the review runs

- Direct edit, `Git operation`, or `internal lane` of the final review -> dispatch a fresh `orch:reviewer` with `worktree=<reviewed worktree absolute path>` and `review_brief=<absolute brief path>`.
- `external lane` of the final review -> invoke the `external review agent` with `mode=final`.
- Final review -> dispatch a fresh reviewer for each unsatisfied required lane, and only for those, on the same complete target.

## Output

- Each reviewer's findings and the parts it reports as not verified.
- Each failed `external lane`, with its reason.

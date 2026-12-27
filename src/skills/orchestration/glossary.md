# Glossary

- `Git operation` = a user-requested merge, rebase, cherry-pick, or revert.
- `accepted-solution coverage` = the intended technical solution or correction and its semantic constraints explicitly fixed by authoritative user/task input, or fixed by accepted Advisor output with exact provenance recorded in the canonical plan or ledger, or by an accepted plan's Root design with its source code or existing-implementation locator recorded.
- `brief review` = a review whose request's first line is `Code review (read-only).` or `Design review (read-only).`; its brief is the request text, or the brief file the request names.
- `staged-state READY` = a staged target that meets every readiness condition, with its `ready_head` (`git rev-parse HEAD`) and `ready_tree` (`git write-tree`).
- `task-source deviation` = a mismatch between the reviewed plan or implementation and the authoritative task source, established from evidence regardless of the wording used in the review result.
- `task-source amendment` = for a ticket, its updated description, a ticket comment, or the spec owner's answer where a clarification was published, stating a changed requirement or a documented deviation from one; for a ticketless task, the user's explicit amendment of the request or acceptance of a deviation from it.
- `unaccepted finding` = a review finding its recipient does not accept after the confirmation, evidence, or user answer it requires.
- Stale `staged-state READY` = current `HEAD` differs from its `ready_head`, or current `git write-tree` differs from its `ready_tree`.
- `external review agent` = the agent the start-hook line `External review:` names; without that line none is configured.
- `review kind` = `design` (design review of a plan), `final` (final review of a normal-product task), or `spec` (review round of a spec-clarification draft).
- `internal lane` = the review by `reviewer`.
- `external lane` = the review by the `external review agent`.
- `required lanes` = the lanes the `External review:` line sets for a `review kind`: `replace` -> `external lane`; `add` -> both lanes; otherwise -> `internal lane`.

# Glossary

- `Git operation` = a user-requested merge, rebase, cherry-pick, or revert.
- `accepted-solution coverage` = the intended technical solution or correction and its semantic constraints explicitly fixed by authoritative user/task input, or fixed by accepted Advisor output with exact provenance recorded in the canonical plan or ledger, or by an accepted plan's Root design with its source code or existing-implementation locator recorded.
- `brief review` = a review whose request's first line is `Code review (read-only).` or `Design review (read-only).`; its brief is the request text, or the brief file the request names.
- `staged-state READY` = a staged target that meets every readiness condition, with its `ready_head` (`git rev-parse HEAD`) and `ready_tree` (`git write-tree`).
- `task-source deviation` = a mismatch between the reviewed plan or implementation and the authoritative task source, established from evidence regardless of the wording used in the review result.
- `specification` = the ticket of a task, or without one the user's request, together with every document and file the user names as a source of requirements.
- `requirements owner` = the user, when the task has no ticket or the user states that its requirements are theirs; otherwise the owner of the ticket.
- `specification channel` = where the `requirements owner` answers questions about the `specification`: the place the user names; otherwise the conversation when the owner is the user, and the comments of the ticket when not.
- `task-source amendment` = a changed requirement or an accepted deviation from one, documented in the `specification` or its comments, or explicitly decided by the `requirements owner` and saved verbatim in the task scratch.
- `unaccepted finding` = a review finding its recipient does not accept after the confirmation, evidence, or user answer it requires.
- Stale `staged-state READY` = current `HEAD` differs from its `ready_head`, or current `git write-tree` differs from its `ready_tree`.
- `external review agent` = the agent the start-hook line `External review:` names; without that line none is configured.
- `review kind` = `design` (design review of a plan), `final` (final review of a normal-product task), or `spec` (review round of a spec-clarification draft).
- `internal lane` = the review by `orch-reviewer`.
- `external lane` = the review by the `external review agent`.
- `required lanes` = the lanes the `External review:` line sets for a `review kind`: `replace` -> `external lane`; `add` -> both lanes; otherwise -> `internal lane`.

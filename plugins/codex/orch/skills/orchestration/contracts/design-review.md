# Contract: design review

## Input

- The proposed plan: initial before first acceptance, or post-start revised before re-acceptance.
- The plan-selected repository/worktree.

## When it is required

- Initial: before Root accepts the plan.
- Post-start: before plan re-acceptance, when the revision does any:
  - replaces the accepted technical approach
  - changes the accepted technical approach's architecture/ownership/interfaces, state machine/invariants, concurrency, transaction boundaries, or failure guarantees
- Rerun: design materially changed after a required review and before (re-)acceptance.
- Otherwise -> no required design review.

## How to write the brief

- For each design review, materialize one new `design-review-brief-<UTC YYYYMMDDTHHMMSSZ>.md` in the task scratch (`orch:agent-boundaries` "Harness scratch"), beginning with `Design review (read-only).`.
- Write the `task_source` field.
- Write the absolute proposed `plan` path.
- Ask for review of the proposed plan against `task_source` and all applicable conventions listed in the plan.
- Ask for blocking and optional findings and what the reviewer could not verify, without an overall verdict.
- Write the `phase` field: `initial` or `post-start`.
- Task with a ticket -> use an exact readable snapshot of the ticket with each `task-source amendment`.
- Ticketless task -> use a readable verbatim snapshot of the original request with each `task-source amendment`.
- Every required lane of one design review -> the same brief.
- Use only source artifacts authorized for the review lane.
- Exclude prior findings, prior conclusions, and Advisor reasoning from the brief.

## How the review runs

- Dispatch a fresh reviewer for each of the `required lanes` of `review kind` `design`, in parallel.
- `internal lane` -> `orch-reviewer` with `worktree=<target worktree absolute path>` and `review_brief=<absolute brief path>`.
- `external lane` -> the `external review agent` with `mode=design`.

## How the result is read

- Review that leaves a plan section or listed convention unread, or a fact that can change its conclusion unverified -> the required design review is incomplete.
- Incomplete design review -> obtain the missing evidence and renew the review, or report the exact gap and stop plan acceptance.
- `internal lane` unavailable while required -> stop plan acceptance and report the capability gap.

## Output

- Obtained review -> each lane's review result with its findings.
- Required design review not obtained or incomplete -> the exact gap.

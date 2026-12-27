# Contract: spec draft

## Input

- The `specification` and the user's request.
- The repository the `specification` concerns.

## Where its artifacts live

- Keep draft artifacts in the task scratch of the repository the `specification` concerns.
- `snapshot.md` holds the dated spec text for review, including each requirement change agreed in the conversation, verbatim with its question and date.
- Create `evidence.md` only for external facts used in the draft, with the source URL and verbatim quote for each.
- `snapshot.md`, `evidence.md`, `draft.md`, and `design-input.md` contain no secrets, credentials, or customer/production data.
- Content needing secrets, credentials, or customer/production data -> cite its source locator instead.

## Which points belong in the draft

- Root uses `orch:spec-review` SR2 to classify qualifying points.
- Include every `product` and `other-team` point in `draft.md`.
- Include a `spec-correction` when it fixes a scope-changing premise about code or a consumer spec (`orch:spec-review` SR1), resolves an acceptance-criterion contradiction or carries the `orch:code-review` CR4 `user decision` mark.
- Keep other qualifying points in `design-input.md` for implementation.
- Spec ready -> report the checked premises to the user without creating a draft.

## How Root writes the draft

- Group points by owner, with `product` and `other-team` before `spec-correction`.
- Each point gives its owner, the fact, the gap or contradiction and a proposed answer or correction.
- Cite each fact by spec section, code `path:line` or the source URL in `evidence.md`.
- `product` -> show how the answers affect the business or customer outcome.
- `spec-correction` -> give the correction without alternatives.
- `spec-correction` about current code -> cite code `path:line`.
- Concurrency point marked `user decision` by `orch:code-review` CR4 -> include the correction, affected modules outside the scope of the `specification` and size estimate.

## Output

- `draft.md` with its companion files, or the ready report with its checked premises.

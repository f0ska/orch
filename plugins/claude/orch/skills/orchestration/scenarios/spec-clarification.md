# Scenario: spec clarification

## Which contract applies when

- Every operation of the scenario -> skill `orch:spec-review`.
- `specification` to analyze -> contract `spec-draft`.
- Discovery, including public-source research -> contract `discovery`.
- Writing or editing `draft.md`, `design-input.md`, `evidence.md`, `snapshot.md`, or a review brief -> contract `spec-draft` "Where its artifacts live".
- Draft written, revised, submitted for review or awaiting publication -> contract `spec-review-round`.

## What must hold before

- Any operation of the scenario -> non-mutating work.
- Publishing = posting the draft's points to a `specification channel` other than the conversation with the user.
- `specification channel` is the conversation with the user -> ask each point of the reviewed draft as contract `user-decisions` "What a question to the user contains" sets.
- Asking the next point in the conversation -> `snapshot.md` holds the previous answer, and the remaining points agree with it.
- Publishing -> explicit user authorization to publish.
- Before publication, Root checks the live spec against the reviewed snapshot.
- Spec changed -> reassess the draft against the entire live spec.
- Requirements changed in substance -> update the snapshot for review.
- Publishing -> the live requirements agree in substance with the snapshot used in the completed review covering the current draft.
- Publishing -> all accepted blocking findings have been corrected.

## When the scenario ends

- Spec found ready and reported -> the scenario ends.
- Clarification published, or every point asked in the conversation settled -> the scenario ends.
- User starts implementation of the clarified `specification` -> scenario `direct-edit` when direct edit qualifies, otherwise scenario `normal-product`.

# Scenario: spec clarification

## Which contract applies when

- Every operation of the scenario -> skill `spec-review`.
- Ticket specification to analyze -> contract `spec-draft`.
- Discovery, including public-source research -> contract `discovery`.
- Writing or editing `draft.md`, `design-input.md`, `evidence.md`, `snapshot.md`, or a review brief -> contract `spec-draft` "Where its artifacts live".
- Draft written, revised, submitted for review or awaiting publication -> contract `spec-review-round`.

## What must hold before

- Any operation of the scenario -> non-mutating work.
- Publishing -> explicit user authorization to publish.
- Before publication, Root checks the live spec against the reviewed snapshot.
- Spec changed -> reassess the draft against the entire live spec.
- Requirements changed in substance -> update the snapshot for review.
- Publishing -> the live requirements agree in substance with the snapshot used in the completed review covering the current draft.
- Publishing -> all accepted blocking findings have been corrected.
- Publishing with a destination the user named -> publish there.
- Publishing without a destination the user named -> publish as an issue-tracker comment.

## When the scenario ends

- Spec found ready and reported -> the scenario ends.
- Clarification published -> the scenario ends.
- User starts implementation of the clarified ticket -> scenario `direct-edit` when direct edit qualifies, otherwise scenario `normal-product`.

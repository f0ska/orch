# Contract: conflict resolution

## Input

- A `Git operation` stopped on a conflict.

## How a conflict is reconciled

- Root reconciles the conflicts under skill `orch:resolving-merge-conflicts`.
- Reconciliation requiring a genuinely new product or design decision -> Root does not settle it; it stays an unresolved choice.

## Before staging a reconciliation

- Root runs only the focused checks selected for the reconciliation.
- Root verifies that `git diff --check` reports no leftover conflict marker.

## Output

- The reconciled conflict paths with their validation evidence, or the decision or evidence gap left unresolved.

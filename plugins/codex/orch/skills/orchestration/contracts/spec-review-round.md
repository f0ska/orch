# Contract: spec review round

## Input

- `draft.md`, `snapshot.md`, and `evidence.md` when present, in the task scratch of the repository the `specification` concerns.

## When review is required

- `specification channel` is the conversation with the user -> review the draft once, before the first question; the three rules below do not apply.
- Review the first draft for a given set of requirements.
- Under unchanged requirements, a revision that adds substantive content beyond accepted corrections or removes a validated conclusion -> review the revision.
- Other revisions under unchanged requirements retain review coverage.
- Root waits for the required review to finish before returning or publishing the draft.

## Who reviews

- Each round dispatches a fresh reviewer for each of the `required lanes` of `review kind` `spec`, in parallel.
- `internal lane` -> `orch-reviewer` with `worktree=<absolute path of that repository>` and `review_brief=<internal brief absolute path>`.
- `external lane` -> the `external review agent` with `mode=spec`, `cwd=<absolute path of that repository>`, and `review_brief=<external brief absolute path>`.

## How to brief a round

- Each reviewer per round receives one new brief: `review-brief-<round>-internal.md` or `review-brief-<round>-external.md`.
- External brief begins with `Design review (read-only).`.
- Brief fields, exactly these, in this order:

| Field | Content |
|---|---|
| `draft` | `draft.md` absolute path |
| `snapshot` | `snapshot.md` absolute path |
| `evidence` | `evidence.md` absolute path, or `none` |
| `method` | `orch:spec-review` SKILL.md absolute path |
| `draft_rules` | absolute path to the draft rules in `spec-draft.md` |

- Request review of the entire draft under `method` and `draft_rules` against the snapshot, current code and supplied evidence.
- Ask that findings be classified under `orch:spec-review` SR3 "When a finding is blocking".
- Require each finding to identify the affected passage or omission, evidence locator, concrete scenario, owner and severity (`blocking` or `non-blocking`).
- Ask that no file under any `.tmp.*/` directory be read other than the files the brief fields name.
- Exclude from the brief: prior findings and Root's reasoning.

## What Root does with the results

- Root edits `draft.md` only after every reviewer of the last dispatched round has returned.
- Root evaluates findings under `orch:spec-review` SR4 and `orch:finding-intake`.
- Root corrects accepted defects in the draft at their cause, including any affected points.
- Root reports dispositions to the user, explaining rejected findings with evidence.

## Output

- Each reviewer's findings, every finding's disposition, and the `draft.md` content the round covered.

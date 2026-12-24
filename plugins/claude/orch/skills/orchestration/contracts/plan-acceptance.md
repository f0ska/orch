# Contract: plan acceptance

## Input

- The Advisor-edited or Root-designed plan, before first acceptance or before re-acceptance.
- The design review result and its finding dispositions, when a review was required.

## How Root evaluates the plan

- Root evaluates the plan against authoritative requirements, conventions, technical constraints and slice feasibility.
- Missing or excess content under `orch:implementation-planning` §P1, including material outside its defined sections -> supported concern.
- Worker-owned choice in the plan -> retain only the governing requirement or invariant.
- Plan correction requires making or revisiting a technical decision -> Advisor revision.
- Otherwise -> Root corrects the plan regardless of who wrote it.

## What must hold before acceptance

- Every supported concern and user-decision boundary settled.
- Every operative user decision reflected in the applicable source, plan or ledger with its provenance.
- No confirmed deviation from the task source remains open after design review.
- Every other design-review finding closed by an applied plan correction, a **Risks** entry, the user's message or answer, or as an `unaccepted finding`.

## When the plan is edited and re-accepted

- Edit and re-accept the plan when new authoritative information or evidence materially changes any:
  - intended scope
  - acceptance
  - architectural decisions or constraints
  - slice decomposition/dependencies
  - validation assumptions
- Materially wrong/incomplete accepted implementation contract -> update and re-accept the plan before affected work continues.
- Other corrections that preserve plan-owned intent -> Root updates the plan without reopening acceptance.

## Output

- The accepted plan, or the supported concerns or open boundaries that block acceptance.

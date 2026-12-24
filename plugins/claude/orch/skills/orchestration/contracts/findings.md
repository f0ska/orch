# Contract: findings

## Input

- Every completed check, design review, implementation review, and integration result not yet routed, with its failed checks, its findings, and the parts a review reports as not verified.
- The user decisions that apply to them, from task sources and, for a normal-product task, the plan and the task ledger.

## How each finding or failed check routes

- Apply the first matching rule:
  1. Finding the user explicitly rejects, or finding or failed check whose specific risk the user explicitly accepts -> closed to the extent of that answer, with its locator; any remaining part continues with rule 2.
  2. Finding marked `user decision` (`orch:code-review` CR4), other than a design-review finding not accepted under skill `orch:finding-intake` -> question until the user answers it; answered correct -> correction; answered otherwise -> closed, with the answer's locator.
  3. `unaccepted finding` -> close it and give the user the reason with the decisive evidence or exact evidence gap.
  4. Failed check after a `Git operation` that also fails on one of its input branches alone -> pre-existing: closed, reported to the user; its correction is outside the `Git operation`.
  5. Optional finding of an implementation review that Root does not adopt -> closed.
  6. Finding or failed check whose correction would override an explicit user instruction or reopen a user-owned tradeoff -> question until the user answers it; answered correct -> correction; answered otherwise -> closed, with the answer's locator.
  7. Otherwise -> correction.
- Confirmed final-review defect of a normal-product task -> before its correction, Root determines the cause, including whether a technical decision caused the defect.

## How a design-review correction routes

- Findings whose correction requires making or revisiting a technical decision -> one Advisor revision with the locators of those findings.
- Other finding -> Root corrects the plan, or records the risk in **Risks** when no plan correction is needed.

## When the result closes an implementation review

- Review result whose findings and not-verified parts are all closed -> closes the review and satisfies the review obligation it answers, for its review target.
- Part a review reports as not verified whose specific risk the user explicitly accepts -> closed, with that answer's locator.
- Other part a review reports as not verified whose missing fact can change the review conclusion -> open until Root obtains that fact and renews only that part of the review.
- Remaining part a review reports as not verified -> closed; report it to the user as unreviewed.

## How to ask the user about a review finding

- Before asking, establish from code, conventions and, for a normal-product task, the plan each:
  - whether its failure scenario is reachable in the project: through entry points, guards, and state transitions in the reviewed code or, for a design review, in current code or under the planned design, from a state the project holds or its ordinary use produces
  - whether the reviewed changes or planned design cause it
  - whether it bears on a requirement source (skill `orch:implementation-planning` §P1)
- Concurrency finding `orch:code-review` CR4 classes blocking -> it bears on a requirement source.
- The question states these facts and recommends the option they decide, or none.
- Root closes no implementation-review finding on that result.

## What is reported to the user

- Review result of a concluded `Git operation` -> report its findings to the user.

## Output

- Every finding and failed check with its state: closed (with its locator when a user message closed it) | question | correction.
- Design-review finding in state correction -> also its route: Root plan correction, Advisor revision, or **Risks** entry.
- Whether the result closes the implementation review.

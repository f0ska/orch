---
name: spec-review
description: Evaluate specification readiness, identify decision owners and assess proposed clarifications against requirements and evidence.
---

# Spec review

## SR1. Sources

- Spec = the ticket, or without one the user's request, and every document and file the user names as a source of requirements, their parent and linked consumer specs, their comments, the answers their owners gave, and the pages they designate as specification.
- External claim, including one from a reviewer -> read the primary source before relying on it.

## SR2. Points

### Which points qualify

- Point qualifies when all:
  - without its answer, the implementer must guess observable behavior or builds something the spec, current code, or a consumer spec contradicts
  - the state or event sequence it decides is reachable within the spec's scope through flows that current code, the spec, or its consumer specs define
- Otherwise -> leave the candidate out.
- Candidate the spec already answers correctly and consistently -> leave it out.
- Concurrency or interleaving candidate -> leave it out unless `orch:code-review` CR4 "When a concurrency finding is blocking" qualifies it.
- Infrastructure-failure candidate that `orch:code-review` CR4 "When an infrastructure-failure finding is blocking" classes non-blocking -> leave it out.
- Under `orch:code-review` CR4 in a specification review, the change the specification requests is the planned design.
- Consumer spec flow the spec does not describe -> check it for points.
- Existing code path that writes or deletes the data the spec touches -> check it for points.

### Who owns each point

- `Product point` qualifies when all:
  - it concerns business behavior, customer experience, scope, or priority
  - the spec does not explicitly leave it to the implementer
  - the spec, current code, and consumer specs give no answer, or several acceptable answers with different business or customer outcomes
  - no answer follows from an existing behavior of the same kind in current code
  - no answer follows from rejecting invalid configuration or input
- Concurrency point `orch:code-review` CR4 marks `user decision` -> classify it as the first matching owner among `product`, `other-team`, and `spec-correction`, or `product` when none of them matches.
- Classify each other point as the first matching owner:
  1. `product`: a product point
  2. `other-team`: needs an action or decision of a named team other than the implementing team
  3. `spec-correction`: wrong premise or contradiction in the spec text with one consistent correction
  4. `technical`: otherwise

## SR3. Review

### What to check

- Check each cited fact at its locator.
- Check each point under SR2 and the supplied draft rules for eligibility, ownership and required content.
- Test each proposed answer against the spec, acceptance criteria, consumer needs and current code contracts.
- Search the whole spec for omissions under the same draft rules.
- Flag missing required content and content the draft rules exclude.

### When a finding is blocking

- Blocking finding qualifies when any:
  - a cited fact is false, or unsettled by its locator or evidence, and a point or proposed answer depends on it
  - a point the spec already answers correctly and consistently
  - a proposed answer breaks a spec requirement, acceptance criterion, consumer-spec need, or current code contract
  - a point the draft rules require is missing
  - the draft includes a point the draft rules exclude
  - a point under the wrong owner where the owner changes who must answer
- Concurrency or interleaving scenario -> blocking only under `orch:code-review` CR4 "When a concurrency finding is blocking".
- Otherwise -> non-blocking.

## SR4. Assessing findings

- Check the alleged defect against the spec, code or primary source.
- Proposed new point -> apply SR2 and the same draft rules used in review.
- A correction changes a premise shared by other points -> reassess those points.

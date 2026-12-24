---
name: code-review
description: Review one bounded change set for concrete semantic defects and contract violations with complete target/requirement coverage and explicit evidence.
---

# Code Review

## CR1. Target

### What to review

- Review exactly the supplied bounded change set or baseline.
- Never invent a branch point, silently substitute `HEAD`, or treat a committed range as work-in-progress when the requested target includes staged/unstaged/untracked state.
- Bad/unavailable refs, ambiguous boundaries, incomplete target material, or missing required specification evidence -> evidence gap, not code finding.

### What defines intended behavior

- Use only explicit task/acceptance/spec evidence and repository contracts that actually apply.
- Do not reconstruct intended behavior from naming or implementation guesses.

## CR2. Semantic review boundary

- Objectively decidable formatter/linter/static-analysis/syntax/type/generated-file/whitespace or equivalent tool-owned properties are mechanical verification, not semantic-review findings.
- Tool-owned rule may support a semantic finding only when the target establishes an independent product/contract consequence or that configured coverage is inapplicable/mis-scoped.
- Tool-owned rule supporting a semantic finding -> assess the product consequence or coverage defect.
- Deterministic commands used only for target inventory or coverage accounting are navigation/coverage evidence, not semantic verification.
- Maintainability/design observation qualifies only when the target creates a concrete supportable risk or cost.
- Otherwise -> omit the maintainability/design observation.

## CR3. Coverage

### How to establish the target inventory

- Establish complete target inventory from the same review identity before semantic disposition.
- Known truncated/partial read does not cover omitted content.
- Known truncated/partial read -> split it and continue while safely inspectable target content remains unread.

### What target and requirement coverage require

- `target coverage` requires every changed path/section to be inspected or explicitly dispositioned as non-semantic/uninspectable with a concrete reason.
- Completeness-sensitive requirement -> use `orch:completeness` §§C1–C2 and §C4 to look for omissions in the available semantic evidence.
- `requirement coverage` requires every material accepted semantic requirement/invariant/compatibility rule/acceptance condition intersecting the target to be checked against implementation and available relevant evidence.
- Within `requirement coverage`, mechanically decidable requirements are dispositioned as mechanical verification.
- Explicit acceptance criterion of the task source whose behavior no test in the target or the existing suite exercises, although a test seam the existing suite already uses can reproduce it, and that `orch:testing` §T1 does not exclude from testing -> blocking finding with the failure scenario: a change breaking that behavior passes the existing suite; CR4 reachability does not apply to it.
- Absence of a new test for behavior outside explicit acceptance criteria of the task source -> no finding.

### How far to trace changed contracts and dependencies

- Changed observable behavior, interface, invariant, or integration contract -> trace materially affected callers, consumers, and integration points, including unchanged code outside the review target.
- Changed observable behavior, interface, invariant, or integration contract -> assess the compatibility of those affected callers, consumers, and integration points in the same review state.
- Changed dependency version or external integration contract -> identify relevant upstream changes from release notes/UPGRADE/CHANGELOG or other verified sources.
- Changed dependency version or external integration contract -> trace the impact of those upstream changes on project consumers, configuration, and integration points.
- Changed dependency version or external integration contract -> missing required adaptation is a defect caused by that change.
- Code outside the review target -> dependency evidence only, not an additional review target, except for a concurrency finding CR4 marks `user decision`.
- Unresolved material compatibility impact -> evidence gap.
- Report only defects caused by the reviewed changes, and concurrency findings CR4 marks `user decision`.

### Which cases and members to inspect

- Changed semantic partition/threshold/range/index/state-transition or analogous branch boundary -> inspect the transition and immediately adjacent meaningful cases on both sides when they are distinct and possible.
- Mechanical cohort disposition qualifies when all:
  - exact membership comes from the bound target
  - one exact transformation/invariant applies to every member
  - deterministic target-wide accounting detects residue/missing/mixed/outlier changes
  - enough exact contexts establish uniform semantics
  - every anomaly or semantically distinct member is inspected individually
- Otherwise -> split the cohort or inspect members individually.

### What to do after a finding

- Finding discovery does not complete coverage.
- Finding discovered -> continue the remaining reviewable target and close that finding class across equivalent/sibling occurrences inside the bounded target.

## CR4. Findings

### What qualifies as a finding

- Finding qualifies only for a concrete correctness, security, data-integrity, business-logic, compatibility, scope/acceptance, or applicable repository-contract defect/risk.
- Optional improvement, style preference, speculative future need, generic smell, or missing/pending runtime evidence is not a code finding unless the target itself establishes a violated requirement.

### What evidence a claim needs

- Material claim in a finding or review summary -> require supporting evidence within the inspected scope.
- Material claim of a risk conditioned on a state/event sequence -> additionally requires that sequence established reachable from current entry points.
- Material claim of a risk conditioned on a state/event sequence not established reachable from current entry points -> omit the claim.
- Negative claim (no other writer, consumer, caller, or occurrence) -> qualifies only when the candidate set is established complete and each deciding candidate is inspected.
- Otherwise -> limit the negative claim to the inspected scope.

### When a concurrency finding is blocking

- `Operator-restorable consequence` = a consequence limited to entity state that an operator restores through an existing application action, without loss of business data or money.
- Concurrency/interleaving finding -> blocking when any:
  - its consequence is not operator-restorable, the reviewed change or planned design introduces the interleaving, and a design without it requires no refactoring outside the task scope
  - it violates an explicit accepted requirement that states a guarantee under concurrent or repeated execution (exactly-once, uniqueness, ordering)
- Other concurrency/interleaving finding whose consequence is not operator-restorable -> blocking with the `user decision` mark when any:
  - the reviewed change or planned design introduces the interleaving, and every design without it requires refactoring outside the task scope
  - the interleaving lies in code the reviewed change or planned design runs through or relies on, and its consequence is irreversible loss or corruption of business data, or irreversible loss of money
  - the interleaving lies in code the reviewed change or planned design runs through or relies on, and it opens a practically reachable security vulnerability
- Otherwise -> non-blocking.
- Logs and other diagnostic data are not business data under "When a concurrency finding is blocking".

### When an infrastructure-failure finding is blocking

- `Infrastructure-failure finding` = finding, other than a concurrency/interleaving finding, whose failure scenario requires, during an operation, a process crash or restart, a timeout, lock expiry, or an unavailable or failing database, lock store, queue, or external service.
- Infrastructure-failure finding that violates an explicit accepted requirement stating behavior under that failure -> blocking.
- Other infrastructure-failure finding whose consequence is operator-restorable -> non-blocking.
- Other infrastructure-failure finding -> this subsection does not set its severity.

### When an instruction-text finding is blocking

- Target changing agent-instruction text (`orch:agent-instructions` I1 kinds) -> load `orch:agent-instructions`; a finding in that text matching no `orch:agent-instructions` I3 blocking case is not blocking.

## CR5. Review frame

- Apply to the complete target, in this order:
  1. Requirement -> change: each requirement -> implementing change or gap.
  2. Change -> requirement: each changed path/hunk -> requirement it serves, or unrequested behavior change.
  3. Each premise about existence, absence or count that the change relies on -> verify it in code against the relevant definitions and uses, covering the full candidate set for absence and counts.
  4. Each invariant the change establishes or relies on -> check that every later change in the target and every changed path writing the same state preserves it.
  5. Each data set or state the change reads or writes -> trace how every other entry point that creates, updates, deletes or transitions it affects the changed behavior.
  6. Each claimed guard -> verify enforcement on the authoritative server or domain path independently of control visibility, enabled state and client-side validation.
  7. Each added or changed assertion -> verify that its fixture exercises the intended case and its comparison fails for the targeted defect even when the wrong result contains the expected value as a prefix or substring.
  8. Implicit contracts: signatures, return values, data structures, business conditions, queries, mapping, serialization, validation, security.
  9. Robustness: nullability, edge cases, backward compatibility.

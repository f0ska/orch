---
name: domain-modeling
description: Domain-model clarification from code and explicit requirements for ambiguous/overloaded terms, competing names, subtle business meaning or state transitions, correctness-sensitive ownership/lifecycle/temporal rules, or design/review requiring a precise domain model.
---

# Domain Modeling

- This skill defines a reasoning method only.
- Lifecycle, ownership, delegation, repository-operation authority, documentation obligations, and approval semantics come from governing instructions.
- The goal is to make the domain model precise enough that the code, tests, interfaces, and discussion use the same concepts.
- Prefer settled domain meaning to be legible in the implementation through names, types, interfaces, states, and enforced invariants.
- Task documentation changes only when the governing task or repository contract requires them.

## Evidence

### Which evidence to use

- Build the model from the strongest available evidence:
  - explicit user requirements and settled acceptance criteria
  - observable behavior and tests
  - domain-relevant names, types, state transitions, interfaces, and invariants in the code
  - existing repository documentation when the repository or governing task treats it as operative

### How to handle conflicts and documentation

- Do not assume either prose or code is automatically correct when they conflict.
- When prose and code conflict, surface the contradiction and identify what decision or evidence would settle it.
- Existing domain documentation may be useful evidence.

## Method

### 1. Identify the concepts

- Separate domain concepts from implementation-only names.
- Establish what each relevant concept means, what it does not mean, and which terms are aliases versus genuinely different concepts.

### 2. Sharpen ambiguous language

- When a term is vague, overloaded, or used inconsistently, make the ambiguity explicit and resolve it from available evidence or the governing decision-maker.
- Do not silently normalize two distinct concepts into one name or invent a distinction unsupported by the domain.

### 3. State invariants and relationships

- For the concepts that matter to the task, identify the rules that must remain true:
  - ownership
  - cardinality
  - lifecycle/state transitions
  - identity
  - allowed combinations
  - temporal constraints
  - other business invariants
- Keep this identification proportional to the task.
- Do not force a full DDD model when a local concept is enough.

### 4. Stress-test with concrete scenarios

- Probe edge cases that distinguish competing interpretations.

### 5. Cross-check the implementation

- Compare the settled model with the relevant code and tests.
- Report contradictions where names, types, interfaces, or behavior encode a different concept than the one required.
- If the code makes a critical distinction difficult to recover, treat that as a design/readability problem rather than compensating with a shadow glossary.

### 6. Keep implementation language aligned

- When implementation is authorized, use the settled concepts consistently in names, types, interfaces, tests, and error language.
- Introduce a stronger type or structural boundary only when it materially encodes a real invariant.
- Do not apply domain patterns mechanically.

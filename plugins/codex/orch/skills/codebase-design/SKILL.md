---
name: codebase-design
description: Shared vocabulary and design constraints for selecting, changing, implementing, or verifying codebase architecture, decomposition, deep modules, seams, interfaces, adapters, and runtime ownership.
---

# Codebase Design

## Vocabulary

- `Module` -> a unit with one caller-facing interface and an implementation.
- `Module` is an architectural unit at any scale, whatever the language or framework calls its construct.
- For module-level design, use `module` rather than generic `component`/`service`.
- `Interface` -> everything a caller must know to use the module correctly, including types, invariants, ordering, errors, configuration, and relevant performance constraints.
- Never reduce an `Interface` to a type signature.
- `Implementation` -> behavior hidden behind the interface.
- `Depth` -> caller leverage: behavior provided per unit of interface knowledge.
- Prefer deep modules over shallow pass-through surfaces.
- `Seam` -> location where behavior can vary behind an interface without editing the caller.
- Seam placement is a design decision distinct from implementation choice.
- `Adapter` -> concrete implementation occupying a seam.
- `Adapter` describes role, not substance.
- `Leverage` -> capability gained by callers from one interface.
- `Locality` -> concentration of change, knowledge, defects, and verification behind one interface.
- `Execution owner` -> runtime authority for driving a mutable resource or state machine.
- An execution owner does not establish a major architectural component boundary.

## Module and seam rules

### How to choose module boundaries

- Choosing module boundaries -> group concepts by shared responsibility, ownership, invariants, and reasons to change.
- Several public contracts or seams serve one coherent responsibility -> keep that responsibility under one owning module.
- Functional roles alone motivate a proposed split -> evaluate it as internal decomposition within the owning module.

### How to size a module's interface

- Deletion test -> if removing the module merely redistributes its complexity across callers, the module is earning locality.
- Deletion test -> if removing the module makes complexity mostly disappear, the module is probably pass-through indirection.
- Split an oversized/incoherent public interface by revisiting module ownership/decomposition, not by masking one module behind multiple unrelated public interfaces.

### Where tests cross the interface

- Deepening or replacing a module boundary -> replace implementation-coupled tests with interface-level behavior coverage only when equivalent invariants/failure modes remain protected.
- Deepening or replacing a module boundary -> keep distinct tests for behavior not adequately exercised through the interface.

### When to add a seam

- Internal seams may exist for implementation/test purposes without becoming part of the external interface.
- One adapter alone does not justify a seam.
- Require at least two credible varying implementations before adding a seam solely for substitutability.
- Do not expose internal topology, scheduler/task structure, or adapter mechanics through the public interface unless that topology is itself a required correctness property.

### Who owns side effects and persisted data

- Side effects are acceptable when ownership is explicit.
- Hidden, ambient, or multiply-owned effects are design defects.
- Each persisted data set has one semantic owning module.
- Writes to a persisted data set follow its owning module's authoritative mutation path.
- Persistence mechanics of a persisted data set may be delegated to a repository or adapter.
- Signaling or handing off work between modules through shared persisted data is a design defect.
- Signal or hand off work between modules through an explicit interface instead, including a persistent queue or outbox with one owning module.

## Choosing a design or correction

- Designs satisfying the same requirements -> prefer the simplest.
- Before introducing asynchronous work, coordination, shared state or a non-trivial abstraction, check whether a simpler design satisfies the same constraints.
- Refactoring -> the code becomes simpler to read, write and maintain for its typical developer tasks.
- Typical developer task becomes harder under the design and no requirement needs it -> reconsider the design.
- Confirmed defect -> trace its cause across affected paths.
- A shared design decision causes the defect -> reconsider that decision against the constraints before patching individual symptoms.

## Runtime ownership

### How to assign execution owners

- Each mutable runtime resource or state machine has one execution owner.
- Choose execution ownership from scheduling, blocking, failure, and timing independence.
- Do not derive execution ownership mechanically from class/module/file boundaries.

### How owners communicate

- Cross-owner communication uses explicit messages, queues, notifications, events, or immutable snapshots.
- Shared mutable state is not an implicit cross-owner interface.

### When to add or keep an owner

- Framework-owned execution contexts remain framework-owned unless evidence requires replacing them.
- Application code consumes framework-owned events/state instead of duplicating the scheduler/lifecycle state machine of framework-owned execution contexts.
- Coordinating execution context qualifies only when it owns real application/domain policy.
- Otherwise -> do not create a polling/coordinator loop merely to bridge independent owners.
- Blocking/slow work must not execute in a higher-criticality owner's path when it can be isolated behind another owner.
- Separate owners when scheduling, blocking, failure, or timing must remain independent.
- Reassess an owner whose runtime work only forwards state between other owners without owning policy or a mutable resource.

### How to contain external dependency failure

- Classify each external dependency (third-party API, remote storage, device, network service) as required or optional for each dependent module.
- Failure of an optional external dependency must not prevent independent modules from initializing or operating.
- Contain an optional external dependency's failure within its dependent modules and their explicit callers.

## Consequence tracing

### How to treat traced facts

- Trace the proposed call sequence, including failure paths, against every code fact it relies on or changes.
- A fact read but not traced is an open risk, not a settled premise.
- Deciding facts readable now -> decide.
- Deciding facts readable now -> do not defer the decision to a later discovery slice.

### Which scenarios to trace

- Apply each trigger below independently when it applies.

| Trigger | Trace |
| --- | --- |
| Shared mutable state: the same row/aggregate/file/cache entry can be written by concurrent executions, including repeated or parallel calls of one entry point (request, cron/worker, webhook, batch) | Interleavings of those writers, check-then-act windows, atomicity, locking, isolation |
| Transaction or multi-step mutation with effects outside it (HTTP/webhook, mail, storage, queue, cache) or a managed resource lifecycle (ORM unit of work/connection/identity map) | Escaping side effects on commit/rollback/retry, resource state after an exception, in-memory state after rollback, staleness in batch/long-running contexts |
| Supported retry, duplicate delivery, or restart after partial completion | Repeated execution against persisted state and external effects, including after a successful first execution; preserve required semantics without assuming idempotence |
| Throttling, deduplication, idempotency, or lookup key | Key vs canonical identity: decoding, normalization, case, collation; bypass through equivalent inputs |
| Changed interface, behavior, or invariant of a module with other callers, implementers, or subclasses (base class, trait, shared service/client) | Identify all dependents in the repository and assess the impact on each |
| Lock, cache entry, or TTL used for cross-execution coordination | Acquire failure/timeout, store error, expiry while held, concurrent state update; each scenario that breaks a coordination invariant |

### How to trace a sequence

- Transaction, resource lifecycle, state transition, or shared state with potentially different execution orders -> trace all:
  - initial state and invariants
  - calls/transitions and mutation owner
  - transaction/lock/resource lifetimes
  - failure/rollback/cleanup and irreversible effects
  - subsequent ordinary public operations
  - permitted concurrency/repetition
- For traced sequences, check required invariants at relevant externally observable or operational intermediate states and after completion, accounting for transaction visibility.

### How to assess residual risks

- Interleaving or infrastructure failure that `orch:code-review` CR4 classes non-blocking, left unfixed -> assess residual risk only for a demonstrated reachable scenario.

## Non-atomic change

- Target design not reachable in one atomic change -> define the migration order.
- Each operational intermediate state on that order -> define its invariants and check it against the rules of this skill.

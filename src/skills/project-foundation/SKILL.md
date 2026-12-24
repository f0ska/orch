---
name: project-foundation
description: Establish, revise, or validate system-level software architecture, including new interactions across major components, by defining and checking components, responsibilities, ownership, dependencies, lifecycle, execution, state mutation paths, external boundaries, composition, persistence, migration constraints, and test seams.
---

# Project Foundation

## Purpose

- Derive architecture from responsibilities, ownership, dependencies, lifecycle, interactions, state, and system boundaries independently of incidental implementation layout.

## Applicability

- Apply when any condition below holds.
  - The work creates a new software system.
  - The work creates a substantial new subsystem whose architecture is not already established.
  - The work introduces a new cross-major-component workflow, dependency path, or persistence integration, or changes the architectural contract of an existing one.
  - The work materially changes existing component boundaries, responsibility boundaries, ownership, dependency direction, lifecycle, execution model, state mutation paths, external boundaries, composition, persistence boundaries, or test seams.
  - The task explicitly validates or audits existing architecture against this skill.
- Otherwise -> skip this skill.

## Architecture validation mode

- Apply this section when the task validates existing architecture without requesting an architecture change.
- Otherwise -> skip this section.
- Use the existing architecture as the subject under validation.
- Define the requested validation scope before evaluation.
- Evaluate the applicable architecture-definition sections against current architecture and available evidence.
- Track insufficient evidence separately from confirmed architecture violations.

## Architecture scope

- `Architecture-definition sections` means `System model`, `Dependencies`, `Composition`, `Lifecycle`, `Execution model`, `State mutation`, `External boundaries`, `Persistence`, and `Test seams`.
- When `Architecture validation mode` applies, the architecture-definition scope is the requested validation scope plus architectural relationships crossing its boundary.
- When `Architecture evolution` applies, the architecture-definition scope is the affected architectural scope plus architectural relationships crossing its boundary.
- Otherwise -> the architecture-definition scope is the entire new system or subsystem in scope.
- Apply every rule in the architecture-definition sections only within the architecture-definition scope.

## Architecture evolution

- Apply this section when the scoped work changes existing architecture.
- Otherwise -> skip this section.

### How to scope the change

- Define the architectural scope affected by the proposed change.
- Establish the current architecture within the affected scope before defining the target architecture.
- Carry forward architecture decisions outside the affected scope unless an affected decision requires them to change.
- Expand the affected scope when a required architecture change crosses the current scope boundary.

### How to define the target

- Define the target architecture for the scoped change.
- Map every affected existing architecture decision to the target architecture.
- Identify every target architecture decision that has no current predecessor.

### How to plan non-atomic migration

- Define migration order when the target architecture cannot be reached atomically.
- Identify every operational transitional architecture state when migration is non-atomic.
- Define the invariants for every operational transitional architecture state when migration is non-atomic.
- Evaluate every operational transitional architecture state against the applicable architecture-definition sections within the affected architectural scope and architectural relationships crossing its boundary.

## System model

### How to identify components

- `Major component` = an architectural responsibility boundary at system or subsystem scale.
- A major component may contain multiple modules.
- Identify the major system components.
- Give each major component one coherent responsibility boundary.
- Define what each major component owns.
- Define explicit non-ownership when omission would make an ownership boundary ambiguous.

### What to assign an owner

- Assign every important mutable state to one authoritative owner.
- Assign every important resource to one authoritative owner.
- Assign every externally visible side effect to an explicit component boundary.

### How to justify a boundary

- Establish responsibility and ownership from behavior and architectural relationships.
- Treat implementation layout only as supporting evidence for responsibility and ownership.
- Explain each major component boundary through responsibility, ownership, dependencies, lifecycle, or interaction boundaries.

## Dependencies

- Define the dependency graph between major components.
- Deriving the dependency graph from imports -> map source units to their architectural owners before aggregating edges.
- Define the allowed direction of every major dependency.
- Require the major-component dependency graph to be acyclic.
- A major-component dependency edge qualifies when the source requires the target's contract, policy, state authority, lifecycle, or control to fulfill its responsibility.
- Otherwise -> no dependency edge.
- Inspect type-only imports, re-exports, registries, global lookup, callbacks, events, interfaces, messages, and other indirection for qualifying dependency edges.
- Justify each non-obvious indirection through a responsibility, ownership, dependency, lifecycle, external, or test boundary.

## Composition

- Define the boundary where the system is assembled from its major components.
- Model system composition as a distinct dependency source directed toward the components it assembles.
- Define how component dependencies are supplied at the composition boundary.
- Keep system composition separate from component behavior.
- Component behavior accesses system composition -> supply the required dependency through the component's declared boundary.
- Make each component's dependencies explicit at its architectural boundary.
- Use declared component relationships as the dependency-access path.

## Lifecycle

- Define the lifecycle of every long-lived component.
- Define when every long-lived component is created.
- Define when every long-lived component becomes operational.
- Define when every long-lived component may stop when stopping is applicable.
- Define how every long-lived component may restart when restarting is applicable.
- Define cleanup semantics when cleanup is required.
- Define shutdown semantics when shutdown is required.
- Define runtime initialization of long-lived components explicitly in the architecture.
- Treat initialization through incidental calls, callbacks, lazy access, or unrelated component startup as an explicit lifecycle decision when used.

## Execution model

- Identify every distinct execution context relevant to application behavior.
- Assign every application-owned execution context to one owning component.
- Distinguish application-owned execution from runtime-, framework-, platform-, or infrastructure-owned execution.
- Add application-level concurrency over lower-level concurrency only when a demonstrated requirement justifies the additional execution layer.
- Define the communication mechanism between application execution contexts when more than one exists.
- Define synchronization ownership for shared mutable state.
- Define state and execution ownership before selecting synchronization primitives.

## State mutation

- Define one authoritative mutation path for every important mutable state.
- Define which components may request each important state change.
- Define which component performs each important state change.
- Route mutation of owned state through its authoritative mutation path.
- Preserve explicit ownership regardless of whether mutation is implemented through calls, events, commands, callbacks, queues, messages, or another mechanism.

## External boundaries

- Identify every architecturally significant external system, device, storage boundary, network boundary, API, user interaction boundary, clock, or other side-effecting dependency.
- Assign every external boundary to one owning component.
- Separate infrastructure or transport concerns from domain or application policy when they have different responsibility boundaries.
- Define lifecycle ownership independently for distinct external integrations.
- Classify each external dependency as required or optional for each dependent component.
- Define initialization dependencies so optional external failures affect only components that explicitly depend on them.

## Persistence

- Identify which state is persistent.
- Assign ownership of the meaning of persisted data.
- Assign ownership of persistence mechanics.
- Define communication between independent components through explicit architectural interaction paths rather than incidental persistence coupling.

## Test seams

- Identify the architectural boundaries through which major behavior can be tested.
- Ensure major behavior is testable through those boundaries.
- Derive abstractions from architectural boundaries rather than mocking needs alone.
- Identify behavior that requires integration testing when an additional abstraction would distort the architecture.

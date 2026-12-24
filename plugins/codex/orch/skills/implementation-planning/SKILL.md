---
name: implementation-planning
description: Canonical implementation plan, source references, slice authority, shared architecture, risks and convention consumers.
---

# Implementation planning

## P1. Plan schema

- The plan communicates the decisions that Workers need to implement their assignments consistently and cannot derive from the referenced sources.

### What makes a plan executable

- The complete plan consists of **Task**, **Canonical conventions** and **Implementation slices**, plus **Design** and **Risks** only where applicable.
- **Task** gives a short title, exact worktree root and scoped paths to the request or ticket, amendments and linked requirements.
- Ambiguous scope or acceptance criterion -> add the settled interpretation beside its reference.
- **Canonical conventions** lists each applicable scope as `source → scope → consumers=<value>` under §P2.
- Convention source = `path#section` for a readable file, otherwise its locator and labeled verbatim wording.
- **Implementation slices** assigns work in one or more executable slices with stable ids (`S1`, `S2`, …).
- An earlier task's plan or ledger is evidence, never a format template.

### What a reference settles

- A scoped reference stands for the full applicable content of a readable source.
- Record only the decisions left open by those references, each once with its evidence locator and material limits.
- Essential source unavailable to a consumer -> include the operative wording as a labeled verbatim quote with its locator.

### What a slice authorizes

- A slice is its id and scoped reference plus any decisions needed to complete the assignment.
- The assignment determines the outcome, modules, changeable contracts, permitted dependencies and direction, ordering, resource constraints and local limits.
- When independently available operations affect the same invariant, identify materially distinct execution orders and specify the required outcome for each.
- Only contracts authorized by the assigned slices may change.
- Name files only when a requirement source fixes them.
- Completeness-sensitive work -> bind the population by its universe and target/non-target dispositions in **Task** or the applicable slice under `orch:completeness` §§C1–C2; its member inventory belongs to the implementation under `orch:completeness` §C3.
- Completeness-sensitive work -> bind each slice to its exhaustive assignment and reproducible accounting predicate under `orch:completeness` §§C2–C3.
- Schedule predetermined deliverable-only closure or status work in the last applicable slice.
- Schedule evidence-dependent closure after the required evidence.

### Where a decision belongs

- Architectural decisions bind ownership, interfaces, invariants or other constraints common to every compliant implementation.
- When multiple modules require the same behavior, establish its owner and the permitted dependency direction for each consumer.
- Record an architectural decision in its slice, or in **Design** when multiple slices must share it.
- Worker-owned choice = a choice the Worker can vary inside the slice while preserving requirements, responsibilities, shared contracts, invariants and architectural constraints.
- Leave Worker-owned choices to the Worker.
- **Risks** holds evidence-backed hazards affecting execution or acceptance, one short entry per risk with its trigger, consequence and locator.

### What supports an obligation

- `Requirement source` = the task and its referenced requirements, an acceptance criterion, a recorded user decision within its scope, a listed convention, or a harness rule.
- `Plan addition` = an execution procedure outside the plan schema or a safeguard that neither a requirement source nor repository configuration requires.

## P2. Convention consumers

- `consumers=root` -> by content, needed only for Root-owned operations (e.g. tracker or commit management).
- `consumers=slices <ids>` -> needed only for work on those slices.
- `consumers=all` -> every plan consumer.
- Unrecorded consumers -> `all`.

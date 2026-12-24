# Contract: plan conventions

## Input

- The task plan and the applicable convention sources: files, saved external snapshots and user-provided conventions.

## How to register a convention

- Root registers each applicable readable convention file in **Canonical conventions** with its exact path, source locator, scope/conditions, and consumers.
- Record conventions without a readable file there with source locators and labeled verbatim wording.
- A current-session saved external snapshot may be registered as a convention source.
- `consumers` values carry their skill `orch:implementation-planning` §P2 meaning.

## When to narrow or re-evaluate consumers

- Before accepting an Advisor-edited plan, Root narrows `all` to `slices <ids>` where the slice decomposition now establishes the exact consumers.
- Slice change that can alter a `consumers=slices <ids>` file's slices -> update its ids, or set `all` when coverage is unconfirmed.

## When discovered conventions update the plan

- Newly discovered or corrected conventions -> update the plan before dependent work.
- Convention update affecting active work -> Root informs affected agents.

## What Root reads

- Before substantive task work, Root reads the plan, its applicable task sources and every listed `consumers=root` convention file.
- Before a Root-performed operation, Root reads every other listed convention file that governs it.

## Output

- The updated **Canonical conventions** section, and whether the change alters the implementation/review contract.

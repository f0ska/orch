---
name: code-architecture
description: Language-independent guidance on package hierarchy, physical module decomposition, file and symbol naming, and responsibility grouping. Use for source-structure reviews and for structural decisions during codebase setup, routine implementation, or reorganization.
---

# Code Architecture

## Scope

- Derive physical structure from the established responsibilities, ownership, and dependency direction of the affected code.
- Use language-native naming, packaging, and discovery conventions to express the structure.
- Add directories only for code or resources in scope.

### When to apply related design skills

- Apply `orch:codebase-design` when the structure depends on an unresolved or changing module boundary, interface, adapter, or dependency direction.
- Apply `orch:project-foundation` when the structure depends on a system-level architecture decision.
- Apply `orch:domain-modeling` when the structure or naming depends on ambiguous domain meaning.

## Package hierarchy and decomposition

### How to group code in packages

- Group code under the responsibility that owns it.
- An established module contains distinct functional roles -> evaluate grouping its source by those roles under "When to split files, packages, or namespaces", considering whether it exposes dependencies or shortens the path from an entry point to the relevant behavior.
- Repeated module-name prefixes identify a coherent subgroup → consider a native package or namespace whose name identifies that subgroup's responsibility within its parent and makes it visible at use sites.
- Keep internal groups within the owning package hierarchy unless an established boundary requires extraction into a separate hierarchy.

### When to split files, packages, or namespaces

- For an optional split into files, packages, or namespaces, split only if the resulting groups serve independently identifiable responsibilities and, for typical changes, the benefit of finding the relevant code and skipping unrelated declarations outweighs the effort of following all added paths and forwarding calls.

### How to assess a structure using typical changes

- When reviewing source structure or deciding whether to split a module, select one or two typical changes to the affected behavior.
- For each change, trace the path from the normal entry point or discovery mechanism to the code that owns the behavior.
- For each change, identify which declarations and dependencies a reader must understand to explain the current behavior.
- For each change, identify the files and contracts it would affect and the tests or entry points that would verify it.
- When considering a different layout, compare it against the current layout using the same changes.
- Support the structural assessment with file or symbol locators for the steps the layout makes easier or harder.

## Names

- Use the established term for the same concept across the affected structure.

### How to name declarations

- Name packages and named modules for the responsibility they own.
- Name files for the responsibility a reader finds there, using the primary declaration's name when native conventions tie the file to that declaration.
- Name classes and other types for the concept they represent or the role they perform.
- Name interfaces for the capability they promise to callers.
- Name functions and methods for the operation or result their callers rely on.
- Name values for the information they hold or the decision they control.

### When to qualify names

- Qualify a concrete implementation's name when the caller or wiring must distinguish its role and the enclosing context does not convey that distinction.
- Omit contextual qualifiers already supplied by the enclosing package or symbol when native imports, use sites, and discovery still make the name unambiguous.

## Application layout

- Keep the top level shallow by separating application source, executable entry points, configuration, and tests using the project's native layout.
- Give templates, public assets, and generated runtime files distinct locations when the application uses them.
- Place transport entry points at the application edge.
- Keep application behavior in the owning application code that the entry points call.
- Place dependency wiring at the application's established composition boundary in a source group whose declared dependency rules permit its construction dependencies.
- Place configuration where the project runtime or build tool loads it.

## Incremental evolution

- Adding or extending a responsibility → assess its home and names as part of the implementation.
- Use existing organization as evidence of how readers find code and how tooling discovers it.
- Reuse an existing group when its name and contents accurately describe the responsibility being added or extended.
- A local grouping or name obscures ownership or mixes responsibilities → correct it within the authorized change when a bounded adjustment preserves the affected contracts.

## Moves and renames

### What to preserve

- A move or rename changes a name or path that consumers rely on → preserve the supported contract unless the task authorizes changing it.

### How to check the result

- Trace the changed paths and names through the affected imports, exports, and registration or discovery rules.
- Check moved or renamed application code through its normal entry point or loader.
- Test paths changed → confirm the test runner discovers the relocated tests.

---
name: design-review
description: Review the technical solution proposed in a plan against the task requirements and distinguish design defects from implementation risks.
---

# Design review method

## What to assess

- Can the proposed architecture satisfy the task source and applicable conventions with all its decisions in force?
- Test that question for decisions in individual slices as well as shared decisions, including those chosen by the user.
- Check premises against code, including other entry points, failure paths, shared state, transaction boundaries, side effects, resource lifetimes, identity and compatibility.
- For each acceptance criterion, test whether the design permits a correct implementation.
- A choice among implementations that meet the same obligations under `orch:implementation-planning` §P1 is outside design review.

## How to distinguish product design defects from implementation risks

- A proven deviation from the task source is a design defect.
- A missing decision is a design defect when the affected parts cannot meet a requirement together without settling a shared obligation.
- An architectural decision that differs from what the project has is a design defect when its **Design** row under `orch:implementation-planning` §P1 is missing or a smaller difference would settle the requirement or systemic problem that row names.
- A `structural element` that is a `plan addition` (`orch:implementation-planning` §P1) is a design defect.
- A typical developer task that the design makes harder without a requirement that needs it is a design defect.
- A refactoring that makes no typical developer task simpler is a design defect.
- For other concerns about the architecture or its implementation, trace a concrete failure from an existing or ordinarily reachable state through entry points, guards and transitions.
- Retain a reachable failure in the product only if it bears on a requirement source or arises from concurrent paths the design introduces, executes or relies on.
- A reachable failure is a design defect when meeting the requirement requires changing an architectural decision.
- Otherwise -> implementation risk.

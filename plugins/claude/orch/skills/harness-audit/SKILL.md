---
name: harness-audit
description: Evaluate whether an agent harness rule changes decisions in practice. Use for evidence-driven audits of existing instructions or behavioral tests of proposed additions, simplifications, and removals.
---

# Harness audit

## Which decision to test

- Start with one rule and the observable agent decision it is meant to change.
- When choosing candidates, look for overlapping safeguards, old exceptions without an observed failure, and procedural detail whose effect is unclear.
- For an existing rule, look for its rationale in version history.
- For an existing rule, look for the behavior it addressed in available session evidence.
- Missing session evidence -> record the gap.
- Missing session evidence -> treat the proposed failure as a hypothesis.
- Explicitly authorized boundary -> test whether the wording enforces the boundary.
- Explicitly authorized boundary -> preserve the boundary in each proposed change.

## How to compare the variants

- Replay the task from the point before the decision.
- Score the first consequential action against a criterion set before the comparison.
- Contradictory next actions in one response -> score the trial as unsuccessful.
- Add a nearby case where the rule should leave the ordinary action available.
- Compare the current text, a shorter variant, and omission when testing whether an existing rule adds value.
- Compare behavior before and after the proposed wording when testing a new rule or fix.
- Hold the case, surrounding instructions, model settings, and noise constant within each comparison.
- Use fresh runs for each variant.
- Run exploratory comparisons on a fast low-cost model, launching a copy of the role contract rather than the user-defined agent.
- Variant showing a difference on the low-cost model -> repeat the comparison on the model that normally owns the decision before relying on it.
- A single response cannot support the decision -> repeat across cases or contexts.
- For a context stress test, use synthetic noise or sanitized excerpts.
- For a context stress test, vary the noise between matched comparisons.
- Testing whether an agent finds and applies a rule -> preserve ordinary rule loading.
- Testing whether an agent finds and applies a rule -> keep the rule text out of the task prompt.
- Use direct questions about the rule to diagnose comprehension when task replay leaves the cause unclear.

## What the evidence supports

- Record the rule locator, material differences between variants, model and context setup, scoring criterion, outcomes by variant, and coverage limits.
- Report whether the model loaded the rule through the ordinary workflow or received it in the test input.
- Synthetic surrounding policy -> limit conclusions to the tested policy and task states.
- Report whether the sampled behavior supports retaining, shortening, or omitting the rule, or warrants more evidence.
- Equal outcomes -> report no observed difference in the sampled cases.
- Proposed weakening of a consequential safeguard -> include a case that reaches the guarded failure.
- Proposed weakening of a consequential safeguard -> confirm the result on the model that normally owns the decision.
- Apply `orch:agent-instructions` when turning audit evidence into a proposed instruction change.

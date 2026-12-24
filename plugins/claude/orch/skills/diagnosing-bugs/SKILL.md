---
name: diagnosing-bugs
description: Evidence-driven diagnosis of application defects, exceptions, wrong or missing data, environment-specific or intermittent failures, and performance regressions. Excludes acceptance-only omissions, specification misunderstandings, and tooling or harness trouble.
---

# Diagnosing Bugs

## Signal selection

### When automation is unavailable

- Automation not reasonably available -> use bounded manual reproduction or environment observation with exact steps/input, observed symptom, and relevant artifact/output.
- Missing access, captured data, or temporary instrumentation -> record the smallest missing prerequisite.
- Manual evidence needs no wrapper script.

### When the mechanism counts as established

- Before remediation, require discriminating evidence supporting the mechanism strongly enough to distinguish reasonable alternatives.
- Mechanism suggested by external sources -> confirm the repository-specific cause with local evidence that distinguishes it from plausible alternatives.

## Signal refinement

- Make assertions specific to the user's symptom.
- Control time, randomness, filesystem, data, and network inputs where useful for determinism.
- Flaky failure -> raise and measure the reproduction rate.
- Flaky failure -> one clean run is not decisive.
- Keep harness effort proportional to expected diagnostic value.

## Reproduction and minimization

### How to confirm the reproduction

- Confirm the observed failure is the reported failure rather than a nearby error.
- Capture the decisive symptom literally enough to check the eventual correction against it.

### How to minimize it

- Repeatable reproduction -> remove inputs, callers, configuration, data, and steps while preserving the failure.
- Manual/external evidence only -> minimize the scenario and evidence set as far as practical without requiring full automation.

## Hypotheses

### How to form hypotheses

- For each live hypothesis, identify observations that would support or contradict it.

### How to choose the next probe

- Rank hypotheses using available evidence.
- Prefer the cheapest probe that most strongly separates the leading alternatives.

### How to update hypotheses

- Update or discard hypotheses when evidence changes.

## Instrumentation

- Give each probe a concrete diagnostic question.
- Tag temporary diagnostic instrumentation with a unique marker for mechanical cleanup.
- Performance regression -> establish a reproducible baseline.
- Performance regression -> use timing, profiling, or query-plan evidence.

## How to choose a repair

- A repair must address the established cause.
- Suppressing a symptom while its cause remains is a workaround.

## How to check a repair

- For regression coverage, apply [testing](../testing/SKILL.md) §T3 and §T4.
- No suitable automated seam -> check the smallest supported repair with the strongest available observation.
- The original failure persists -> check whether the repair ran and whether the evidence still supports its causal premise.

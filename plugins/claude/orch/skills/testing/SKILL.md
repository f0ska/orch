---
name: testing
description: Test selection and placement, visual verification of UI changes, and red-green TDD for defect work with a regression-test seam.
---

# Testing

## T1. Test selection

- Each §T1 rule applies to a new test and to each assertion or data-provider row a change adds to or rewrites in an existing test, judged as a test of its own.
- The §T1 rules on regression cost and on framework wiring do not apply to the §T3 regression test of a defect.

- Behavior whose regression costs none of money, persisted data, user-visible state or output, concurrency safety, access control, a performance or resource limit the requirements state, or a contract another module relies on -> do not test it.
- Test asserting only the framework wiring the code under test declares -> do not write it.
- Test whose only assertions are calls on mocks of internal collaborators -> do not write it.
- Test whose only assertions are that mocks were called, without the calls' arguments -> do not write it.
- Test whose outcome the code under test cannot change, because mocks or stubs supply both its expected and its actual value -> do not write it.
- Test of a branch no reachable input can trigger -> do not write it.
- Test whose assertions a stronger test of the same behavior already makes -> do not write it.

## T2. Test placement

- Behavior added to a surface existing tests the assignment may change already exercise -> extend one of them with assertions, scenario steps, or data-provider rows unless the behavior needs setup that contradicts the setup of each of them.
- Extra fixture data the existing test's assertions tolerate does not contradict its setup.
- Variant of a tested behavior that differs only in inputs and expected outcome -> add it as a data-provider row of that test when the assignment may change that test.

## T3. Red-green for defects

### When it applies

- Apply to defect work when a regression-test seam exercises the real target failure pattern.
- Otherwise -> do not require TDD and do not add a surrogate test that cannot reproduce the defect mechanism.

### How red-green proceeds

- Add the regression test before the production fix.
- Apply the smallest supported production fix after RED is established.
- GREEN qualifies only when the same regression test passes after the fix.
- Re-check the original failure signal after GREEN when it is distinct from the regression test.

## T4. Expectations

- Test expectations must come from an independent behavior contract or established example.
- Do not weaken or rewrite the expected behavior solely to make the current implementation pass.
- Keep regression coverage that protects fixed behavior unless the governing test strategy requires an equivalent replacement.

## T5. Test seams

- A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside.
- Test at seams already supported by the settled behavior, design, repository evidence, and acceptance criteria.
- Do not introduce a public seam solely for test convenience.
- Materially unresolved seam placement -> route the decision through the governing workflow.
- No valid behavioral test at a supported seam -> report the exact limitation through the governing workflow.

## T6. Visual verification

- Select the affected UI states and the viewport sizes relevant to their use.
- Require visual inspection of each rendered state at each selected viewport size.
- When a design or reference is supplied, include comparison against it in the visual check.
- Changed UI interaction -> compare it with the project's design system or existing UI for the same action, allowing a different pattern only when a requirement prevents reuse.

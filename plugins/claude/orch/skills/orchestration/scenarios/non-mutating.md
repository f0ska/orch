# Scenario: non-mutating

## Which contract applies when

- Discovery beyond bounded inspection of exact known locators -> contract `discovery`.
- Diagnosis -> skill `orch:diagnosing-bugs`.

## What must hold before

- Any operation of the scenario -> no plan, ledger, or Advisor.

## When the scenario ends

- A user-supplied log confirms a defect caused by the agent's immediately preceding work -> Root may correct that defect within the original scope without a separate repair request, unless the user limited the task to diagnosis.
- Before any authorized repository edit outside harness scratch, other than a `Git operation` -> enter scenario `direct-edit` when direct edit qualifies, otherwise scenario `normal-product`.

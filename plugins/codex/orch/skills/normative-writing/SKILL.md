---
name: normative-writing
description: "Agent-facing normative-text authoring, revision, review, and validation: plans, conventions, ledgers, agent briefs/instructions, skills/recipes, and machine-facing review/audit reports."
---

# Normative writing

### When it applies and what takes precedence

- Scope: authoring, revising, reviewing, or validating agent-facing plans/conventions/ledgers, agent briefs, harness/repository instructions, skills/recipes, and machine-facing review/audit reports.
- Human-facing user communication and ordinary product documentation are out of scope unless another governing rule marks them as agent instructions.
- Another governing contract explicitly requires content -> preserve it without omission, paraphrase, or weakening.
- This skill constrains presentation, not required semantics.
- Another governing contract requires conflicting authored content -> stop and report the exact conflict.
- Another governing contract requires conflicting authored content -> do not invent an exception.

### How to write each item

- Write one authored rule, constraint, decision, verdict, or evidence item per line.
- Adjacent rules with the same condition -> repeat that full condition on each line, not a shortened alias.
- Use bullets, tables, fields, or short ordered recipes for authored normative text.
- Source content required verbatim -> label the payload as quoted.
- Source content required verbatim -> preserve the payload unchanged, including multiline or narrative prose.
- Quoted verbatim payload -> apply presentation rules only to the authored wrapper and derived interpretation.
- Preface, when present -> contain operative content, not task, change, or surrounding-story retelling.
- Attach the smallest useful locator to each decision-bearing item when available: artifact/path:line, page/id, command, gate/slice id, or evidence locator.
- Do not include free-form explanatory rationale, stylistic connective prose, or historical narration.
- Format evidence as `check -> result` or equivalent structured fields/table.
- Keep raw transcripts/output outside the normative artifact unless exact bytes are required evidence.

### How to state classifications

- For an exhaustive classification boundary, define the predicates for one polarity only.
- Express the classification's logical complement as `otherwise -> <class>`.
- Keep genuine classification exceptions explicit.
- Put the decision or polarity before enumerated predicates: `qualifies when all ...`, `reject when any ...`, or equivalent.

### How to group a section's rules

- Section rules answer different reader questions (e.g. when it applies, who acts, how, what to do with the outcome) -> group them under `###` subheadings, one per question.
- Subheading names the question its rules answer.
- Order subheadings as the reader meets the questions during execution.
- Otherwise -> no subheadings.
- Rule applying to the whole section -> place it under the section heading, before the first subheading.

### How to compress after authoring

- After authoring or revising, delete every authored item or phrase whose removal leaves all required actions, boundaries, decisions, verdicts, and evidence interpretations unchanged under governing contracts.
- Compression must preserve every operative condition, exception, authority boundary, executable recipe, acceptance criterion, and required evidence locator.
- State each normative action once, using one polarity.
- State an opposite-polarity rule only to define an explicit exception or boundary.

### How to repair an observed ambiguity

- An existing rule has produced an observed conflicting interpretation or failed application -> rewrite that specific rule as a short deterministic recipe or `before -> after`.
- An existing rule has produced an observed conflicting interpretation or failed application -> do not add a broad exception.
- Do not invent ambiguity or exception paths for hypothetical cases.

### How to validate or review existing text

- Validation/review of in-scope text -> apply every applicable rule in this skill to the existing text.
- Validation/review of in-scope text -> report each confirmed violation with the smallest useful locator.
- Validation/review of in-scope text -> rewrite only when the task also requests revision.

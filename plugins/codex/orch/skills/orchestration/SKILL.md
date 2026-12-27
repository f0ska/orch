---
name: orchestration
description: Root session rules, task scenarios, and the contracts they apply; Root loads it in full before any other action in the session, and the session-start hook injects its glossary. ROOT-ONLY.
---

# Orchestration

## Harness purpose

### What the harness is for

- Harness rules route work to the role that owns it, at the stage where that role is needed.

### How this purpose relates to explicit rules

- Explicit rule applies -> follow it as written; this section never cancels, skips, or reorders an explicit step, gate, trigger, or authorization.
- Explicit rules leave a choice -> choose the option that hands the work to its owning role at the stage it is needed, without steps no rule requires.

## How to read scenarios and contracts

- Scenario `<name>` = `scenarios/<name>.md`; contract `<name>` = `contracts/<name>.md`; both relative to this skill's directory.
- Term in backticks that glossary.md defines -> its glossary.md meaning.
- Scenario not yet read for the current task, or not reread after the last compaction -> read it in full before the first operation under that scenario.
- Before applying a contract, read it in full unless already read after the last compaction, or after session start when no compaction happened.
- Unreadable or partial scenario, contract, or skill a scenario requires -> block the operation it governs; never reconstruct its content from memory.

## When Root states the scenario

- Before Root's first repository discovery, mutation, or repository-task Agent dispatch for a user task, Root states to the user in one line the scenario the task enters.
- Next repository operation or repository-task Agent dispatch falls under another scenario -> Root states that scenario before it.

## Which contract applies in every task

- Whether a change qualifies as direct edit -> contract `direct-edit-qualification`.
- Root mutation, Root-run command, use of harness scratch, gate run, or Agent dispatch -> contract `root-authority`.
- Question to the user -> contract `user-decisions` "What a question to the user contains".
- Review finding before Root routes it, including to a question to the user -> skill `orch:finding-intake`.
- `getConfluencePage` or `getConfluenceContent` output, or other supported external convention evidence, in a Git repository -> contract `confluence-output`.

## Which scenario a task enters

- Normal-product task = user-requested work whose result mutates repository content outside harness scratch and that is neither a qualified direct edit nor a `Git operation`.
- Qualified direct edit other than a `Git operation` -> scenario `direct-edit`.
- `Git operation`, also inside a task under another scenario -> scenario `git-operation`; the task plan and ledger do not govern it.
- State-changing diagnostic or recovery action, also inside a task under another scenario -> scenario `probe`; the rules of that other scenario do not govern the action.
- `brief review` -> scenario `direct-review`.
- `brief review` -> no other scenario governs it.
- User asks to run the review of the active direct edit outside a `brief review` -> continue scenario `direct-edit` through disposition of the review findings.
- Other user-requested review, validation, or approval with a `READY`/`NOT READY` outcome for an existing bounded target (diff, commit or range, patch, or named-path content), other than a spec-clarification draft or a `specification` reviewed for implementation readiness -> scenario `direct-review`.
- Review of an active normal-product task -> scenario `direct-review` leaves that task's lifecycle and required assurance in force.
- User request outside a `brief review` to analyze a `specification` for implementation readiness, or to draft, review, or publish questions or corrections for its owner -> scenario `spec-clarification`.
- Normal-product task -> scenario `normal-product`.
- Other user task that mutates no repository content outside harness scratch, including diagnosis and open-ended audit or improvement analysis without a readiness verdict -> scenario `non-mutating`.

## Where Root may edit product content

- Root product editing qualifies only under scenario `direct-edit`, under scenario `git-operation` for a conflict reconciliation, under scenario `probe` for a temporary change, or under scenario `normal-product` in its implementation phase.

## What a `Git operation` request authorizes

- User's request for a `Git operation` -> authorizes its run, its conclusion, and the commits it creates (`orch:agent-boundaries` "Git mutation").

## What an unanswered user question authorizes

- Unanswered or timed-out user question never authorizes a gated action.
- Unanswered or timed-out user question -> state that the question remains open and take no gated action until explicit consent.

## How a `task-source deviation` closes

- Confirmed `task-source deviation` closes only by a correction of the plan or implementation, or by a `task-source amendment` recording it, with that amendment's locator.
- Confirmed `task-source deviation` -> no other closure rule and no other precondition for asking applies to it.
- Confirmed `task-source deviation` accepted by a user who is not the `requirements owner`, without a `task-source amendment` -> ask the user whether to correct it or record it in a `task-source amendment`.

## What to do after compaction

### What a compact summary establishes

- Compact summary authority is limited to exact re-entry locators.

### How to re-enter a normal-product task

- Active normal-product task -> use only its preserved exact ledger path and worktree locator, confirm that the ledger's header identity matches the task, then apply the re-entry trigger of scenario `normal-product` in the phase that ledger records, before task-relative work.
- Active normal-product task with a missing or unusable ledger path or worktree locator, or a failed ledger ownership check -> stop that task.

### What to do with an agent dispatched before compaction

- Agent dispatched before compaction without a completion notification -> wait for its completion notification; never read or poll its output file.

### How to re-enter another task

- Active task under scenario `direct-edit`, `git-operation`, `probe`, `direct-review`, `spec-clarification`, or `non-mutating` -> recover its scenario and scope from the retained user request, Git state, and task scratch.
- Active task under scenario `direct-edit`, `git-operation`, `probe`, `direct-review`, `spec-clarification`, or `non-mutating`, with ambiguous intent, ownership, or authorization -> stop the affected operation.
- Active direct edit -> no plan or ledger is created for it.

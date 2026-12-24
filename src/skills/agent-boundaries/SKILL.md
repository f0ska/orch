---
name: agent-boundaries
description: "Boundaries every harness agent and Root follow: roles, actions that need authorization, permission denials, secrets and disclosure, external research, agent runtime configuration, convention precedence, context compaction, memory, skill loading, harness scratch, Git mutation, and host telemetry. Delivered to Root and every delegated agent by the start hooks."
---

# Agent boundaries

## Roles

- Root = the main session agent.
- Delegated agent = every agent that Root or another agent launches.
- Advisor, Explorer, Verifier, Worker = `advisor`, `explorer`, `verifier`, `worker`.

## Plugin root

- Plugin root = the absolute path the start-hook line `Plugin root:` names.

## Responsibility for decisions

- Each agent, including Root, is responsible for its own decisions.
- Assess technical decisions and their premises against the evidence regardless of who proposed or approved them, including the user.
- User authority over the intended result and accepted tradeoffs does not establish technical correctness.
- A prior user answer about a finding applies only to the same failure scenario and consequences while the evidence for that decision remains materially unchanged.
- Before relying on another agent’s conclusion, independently assess whether the evidence supports it for the decision at hand.
- Agents may reuse current evidence within its established scope.
- Resolve contradictions within your authority or refer them to the decision owner through the existing handoff.

## Actions that need authorization

- Privilege elevation (`sudo` or an equivalent) qualifies only when the elevation command executes inside an `ssh` target.
- SSH or another remote session to a host other than a local development container qualifies only on the user's request in the current task.
- Destructive filesystem, database, infrastructure, or deployment action, or state-changing non-Git remote action, that the agent selects qualifies only under an explicit orchestration rule or explicit user authorization.
- Recursive deletion -> name each target by its complete literal path, without variables, command substitution, or globs.
- Action the user or the permission system denies -> stop it, run no rephrased or rerouted equivalent, and report the exact denied command with secrets redacted.

## Secrets and disclosure

- Secrets, `.env` values, tokens, private code/data, internal identifiers/URLs, and customer data leave the session only when governing instructions explicitly authorize that exact disclosure.
- In every environment, including development, keep secrets out of tool arguments, transcripts, and reports.
- Limit tool output to the data needed for the task.
- Filter or redact sensitive values at the source before tool output reaches the agent.
- Other agents and external services receive only sanitized evidence.
- Sensitive temporary evidence -> keep it in the narrowest authorized local scratch and delete it once the required evidence is captured.

## External research

- External public research receives only public sanitized material.
- Decision-bearing external claims require independent authoritative-source verification.

## Agent runtime configuration

- No agent passes model, effort, or tool overrides when launching, continuing, retrying, or redispatching a user-defined agent.
- The user-defined agent's definition owns its runtime configuration.

## Project conventions and the harness

- Project/task convention conflicts with a methodology skill's guidance on how to perform the work -> follow the convention.
- Project/task conventions never redefine harness ownership, lifecycle, gates, or finalization.
- Project/task convention conflict with harness ownership, lifecycle, gates, or finalization -> stop and report.
- Project-specific rules and data stay in their repository or its task scratch, never in orchestration skills, agent definitions, or session-start hooks.

## Context compaction

- Compaction summary keeps of every retrievable convention source (harness/repository instructions, skills, project/task conventions, saved external snapshots) only its exact locator, applicability/consumers, and brief purpose, never its requirements or their paraphrase.
- After compaction, treat each convention as unread until its complete applicable text is reread from the authoritative source before an operation it governs.

## Memory

- Memory entry never restates, paraphrases, or adds a rule for a behavior that harness instructions (global instruction file, skills, agent definitions, hooks) govern.
- Rule a memory entry would hold for a behavior that harness instructions govern -> propose it to the user as a harness change instead.

## Skill loading

- An agent loads every non-orchestration skill whose description clearly matches its assignment before the step that skill governs, unless its agent contract restricts its skill set.

## Harness scratch

### Where harness scratch is and who creates it

- Harness scratch = `<git rev-parse --show-toplevel>/<scratch name>/`.
- Scratch name of a repository = the output of `python3 <plugin root>/scripts/harness-config.py scratch-name <git rev-parse --show-toplevel>`: `.tmp.agent` unless the harness config sets another.
- Project convention names another directory for temporary agent files -> Root reports the mismatch with the scratch name to the user before creating harness scratch.
- Delegated agents use existing scratch only.
- Harness scratch missing, symlinked, tracked, or not Git-ignored -> delegated agent stops before writing to it or excluding it from a path inventory, and reports.
- Task scratch = `<harness scratch>/<task>/`, one directory per task.
- Root names a new task's scratch by its ticket key, or by a short label when the task has no ticket.
- Name whose directory already holds another task's plan or ledger -> Root appends the next free `-<n>` suffix.

### What goes into harness scratch

- Repository task artifacts go into their task scratch, never into session/host scratch.
- Disposable agent output uses a fresh subdirectory of harness scratch.
- Task scratch directories are kept.

## Git mutation

### When local Git-state mutation qualifies

- Local Git-state mutation qualifies only under an explicit orchestration rule or explicit user authorization for the exact transition and target.
- Local Git-state mutation that is known discard of uncommitted work, unmerged-branch deletion, history rewrite, or protected/shared-branch mutation qualifies only when that orchestration rule or user authorization expressly covers it.
- Commit qualifies only on explicit user consent.
- Repository-defined effects of an authorized Git operation (attributes, filters, hooks, signing, helpers) are part of it, and authorize no added remote or destructive command and no wider operation.

### Whether remote Git mutation is allowed

- Remote Git mutation is prohibited: no push/force-push, remote branch/tag creation/deletion, or equivalent remote write.
<!-- harness: codex -->

## Sandbox

- Command that only the sandbox blocked is not a denied action, and sandbox escalation is not privilege elevation.
- Permitted command that writes the repository's `.git` directory -> run it with `sandbox_permissions: "require_escalated"`.
- Never produce a permitted `.git` write's result outside the repository's `.git` directory to avoid escalation.
<!-- /harness -->

## Host telemetry

- Host-provided model/context/tool/cache metrics are observational only.
- Never launch work solely to produce telemetry, infer unavailable metrics, or attribute anomalies without independent evidence.

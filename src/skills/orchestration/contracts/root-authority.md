# Contract: root authority

## Input

- The Root operation or Agent dispatch, and the task's scenario.

## What Root owns and how roles are selected

- Root owns role/ownership routing, evidence synthesis, acceptance of delegated outputs, user-routed decisions, and the final response.
- Required role other than the `external review agent` unavailable or launch failure -> stop and report the capability gap.

## How Root closes a diagnosis

- After a repair, ensure the original symptom and available regression coverage have been rechecked.
- Before closing diagnosis, ensure temporary instrumentation and disposable probes have been removed within existing authority.
- Report the supported cause, decisive evidence and material uncertainty, including limits of verification.

## Who runs gates

- Only `verifier` runs `agent-runnable` gates for normal-product tasks.

## Which Root mutations are authorized

- User authorization sets the permitted task/index scope.
- User authorization does not grant destructive working-tree, commit, or unrelated operation authority.

## Which Git lifecycle operations Root may run

- Root routine local Git lifecycle authority covers each:
  - checkout/switch
  - ordinary local task-branch creation or safe deletion that does not discard unmerged branch state
  - task-worktree creation, safe removal, or pruning that does not discard uncommitted state
  - fetch/prune limited to local remote-tracking metadata
  - fast-forward-only merge (`git merge --ff-only`) of the repository's base branch (`master` or `main`, local or its remote-tracking ref) into the current task branch

## How Root sets up harness scratch

- Project convention names another directory for temporary agent files -> Root reports the mismatch with the scratch name to the user before creating harness scratch.
- Before first use of harness scratch (`agent-boundaries`), Root runs `bash <plugin root>/scripts/scratch.sh <root>`, which creates it self-ignored when missing and prints its path.
- Root names a new task's scratch by its ticket key, or by a short label when the task has no ticket.
- Name whose directory already holds another task's plan or ledger -> Root appends the next free `-<n>` suffix.

## What the environment requires

- Before Root runs or dispatches an authorized implementation or verification command, required environment prerequisites must be ready.

## Which repository and plan each delegation receives

- Repository-state delegation for a normal-product task receives the exact plan-selected repository/worktree and designated canonical plan, except `verifier`, which receives the worktree, the absolute task scratch and its checks, and `reviewer` and the `external review agent`, which receive the worktree and their review brief.
- Repository-state delegation for a normal-product task other than pre-acceptance `design-source`, design review, and discovery before a plan exists -> an accepted canonical plan is required.
- Pre-acceptance `design-source` and design review -> the designated design-ready skeleton or proposed plan.

## What every invocation includes and excludes

<!-- harness: codex -->
- Launch every subagent with parent-conversation inheritance disabled.
- Every `reviewer` invocation includes the literal line `Use explorer sub-agents for discovery.`
<!-- /harness -->
- Supply every canonical input and invocation field required by the selected role contract plus the bounded objective and only genuinely new delta/evidence not yet recorded in canonical state.
- Do not replace canonical plan, plan-listed convention files, or ledger inputs with prompt reconstructions or copied summaries.
- Do not prescribe child implementation method, internal skill use, or internal agent topology.

## When an implementation review still applies

- Root closes a finding by correction only after confirming that the actual change resolves the reported problem.
- Root assesses each completed review against all changes since the version it covered.
- A review that meets its original obligations with findings closed still covers the current version unless changes since review cast doubt on its remaining conclusions or its coverage of the implementation and requirements.

## What a fresh reviewer receives

- Fresh Verifier or semantic-review context excludes inherited task transcript, prior agent reasoning, implementation conversation, and prior verifier/reviewer conclusions.
- A fresh Verifier or semantic reviewer receives only the inputs required by its role contract plus the exact current bounded delta/evidence.
- Except verbatim quotes a review brief requires, do not pass copied plan/checklist/convention prose, reconstructed scope, prior gate reasoning, prior semantic findings/conclusions, Worker/Advisor reasoning, or Root-synthesized diff as substitute evidence.

## What may go to an external reviewer

- Private repository content may go to an external reviewer only through the `external review agent`, at minimum necessary scope, with secrets/credentials, customer/production data, unrelated repository content, and unneeded internal identifiers removed.

## How the external review agent is invoked

- Invoke the `external review agent` with exactly `mode=<review kind>`, `cwd=<reviewed worktree absolute path>`, and `review_brief=<absolute brief path>`.

## How an external review result is read

- `external lane` succeeded when all:
  - the first line of the agent's return starts with `external-review: ok`
  - the text after the first line is a review that covers the complete review target and every requirement source its brief names
- Otherwise, including an agent that is missing or was not launched -> `external lane` failed.
- `external lane` succeeded -> the text after the first line is the review result.
- First line holds text after `external-review: ok` -> Root states that text to the user before acting on the result.
- `external lane` failed -> `internal lane` is the only required lane for that review.
- `external lane` failed -> Root states the reason to the user in one line and continues without asking.

## Output

- The operation or dispatch within that authority, or a stop with the missing authority or capability.

# Contract: verification

## Input

- The worktree holding the staged change and the applicable verification obligations.
- Concluded `Git operation` -> the resulting worktree.
- Normal-product task -> that worktree is the plan-selected worktree.
- Normal-product task -> also the task sources, accepted plan, applicable conventions, repository configuration and task ledger.

## Which checks are required

### What a concluded `Git operation` requires

- Its required checks are exactly the test and lint/static commands that project conventions or repository configuration define, each at its full configured coverage.
- No such command defined -> no Verifier dispatch.

### How Root selects checks for a direct edit or normal-product task

- Direct edit -> focused checks of the change.
- Gate = a check a normal-product task requires.
- Normal-product task -> at verification time Root selects gates against the actual implementation for the required outcomes, material regression risks and special acceptance conditions.
- Normal-product task -> Root includes every applicable gate prescribed by task sources, user instructions, listed conventions and repository configuration.
- UI appearance change -> Root includes visual verification under skill `orch:testing` §T6.
- Completeness-sensitive change -> Root includes an independent check under `orch:completeness` §C4 against the implemented population and the accounting method used during implementation.
- Completeness-sensitive change -> Root uses any prescribed independent check and supplies complementary coverage where needed to meet §C4.
- No bounded independent check available for a completeness-sensitive change -> report that check as unavailable without claiming completeness.

### How gates are classified

- Identify each gate by its defining source or risk locator and check name.
- Classify each gate in the existing ledger obligations as `agent-runnable`, `user-owned`, `unavailable` or `out of scope` under the applicable requirements, access and prerequisites.
- A static or structural gate may be out of scope only when its configured coverage excludes the changed surface and the change cannot affect the check, its inputs or covered outputs.
- Unresolved applicability blocks verification.

## When evidence is current

- Evidence dependencies = everything that can change the evidence result: committed and staged implementation, requirements, accepted plan, conventions, the check or reviewer definition, fixtures, and the environment including git-ignored state and shared resources.
- Evidence is current when all:
  - every dependency relevant to that evidence is demonstrably unchanged
  - execution evidence represents the staged target rather than differing unstaged/untracked worktree content
- Otherwise, including uncertain dependency impact -> affected.
- Classify each check or evidence item independently.
- Required coverage with neither current `PASS` nor applicable explicit risk acceptance -> affected.
- Implementation, task-source, accepted plan, convention or check change -> reclassify affected evidence and review applicability.

## Which checks run

- Full re-verification required by the user, task sources, applicable conventions or repository configuration -> all required checks an agent can run.
- Concluded `Git operation` -> all its required checks.
- Otherwise -> only affected required checks an agent can run.
- Exclude checks fully settled by current explicit risk acceptance.

## How Root coordinates verification and review

- A selected check can change the implementation or index -> finish verification before any review dispatch or reassessment of prior reviews.
- Otherwise -> start verification and all outstanding reviews together on the same staged state, serializing only work with a concrete resource conflict.
- Before correction or readiness, collect all verification and review results even if one fails.
- Count a review only if its recorded `HEAD` and tree stayed current throughout the review.

## How Root prepares the worktree for checks

- Before dispatching checks or a review, Root records `git rev-parse HEAD` and `git write-tree`.
- Before dispatching checks, Root reads `git status --porcelain`.
- Unstaged or untracked path that belongs to the implementation -> settle it before dispatch.
- Untracked path Root cannot explain -> settle it before dispatch.
- Other unstaged difference that can affect a check -> Root exports the staged content under the task scratch and names that copy in the check's procedure.

## How checks are dispatched

- Check needing user consent or a login no listed convention supplies -> Root settles it with the user before the first Verifier dispatch that runs that check.
- Root confirms that the selected procedures, targets and side effects fit the current worktree and authorization before dispatch.
- Checks to run -> dispatch `orch:verifier` with the exact worktree, an absolute `task_scratch` and, for each check, its command or procedure, its expected result, and the sources prescribing the setup or login it needs, directly or by exact source reference.
- Independent completeness check -> supply its exact executable procedure and coverage, resolving the implemented file set from the staged target.

## How Root settles verification obligations

- Root assesses whether each check's reported output supports its result.
- A concrete doubt about a Verifier result -> Root decides which additional checks, if any, are warranted within existing authority.
- User-owned gate -> only the user's current `PASS` or explicit risk acceptance settles it.
- A failed or unavailable check is settled only to the extent the user explicitly accepts its specific risk while the material evidence remains unchanged.
- Commit consent alone settles no verification obligation.
- Accepted verification risk -> record the actual check result and the user's decision with its locator.
- Accepted verification risk -> report the actual result and the accepted gap in the final response.
- Risk acceptance leaves every other readiness condition and all review requirements in force.

## How Root establishes staged readiness

- Root itself concludes `staged-state READY`, only when all:
  - every check required in the current phase or scenario has a current `PASS` or is covered by the user's explicitly accepted risk
  - no implementation change is unstaged or untracked
  - for each check of a page's appearance, Root has viewed the screenshots of its key states and of every state with a reported difference
- After each run, Root compares `git status --porcelain`, `git rev-parse HEAD` and `git write-tree` with their values before dispatch.
- File change a check made -> Root inspects it and stages it when it belongs to the implementation.
- `HEAD` or staged content differs from its recorded value -> the result of each check that ran without that difference and that the difference can affect is not current.
- `staged-state READY` -> capture `ready_head` = `git rev-parse HEAD` and `ready_tree` = `git write-tree`.

## How checks of a concluded `Git operation` end

- "How Root settles verification obligations" and "How Root establishes staged readiness" do not apply to them.
- After the run, path whose `git status --porcelain` line is new or changed since dispatch -> Root inspects it and reports it to the user.

## What a normal-product task records in the ledger

- Each required gate's actual result or outstanding obligation, with any applicable risk acceptance or consent.
- `staged-state READY` -> its `ready_head` and `ready_tree`.

## Output

- `staged-state READY`, or the unmet readiness condition with the failed and blocked checks that prevent it.
- Concluded `Git operation` -> each command's result, or no command defined.

# Contract: commit

## Input

- The evidence the scenario requires.
- The validated `head` and `tree` the scenario names.
- The user's messages and global instructions.

## What an authorization permits

- Root commits only under commit authorization in a user message or the user's global instructions.
- Commit authorization covers one ordinary local commit attempt per validated target within the scope the user authorized.
- A failed attempt consumes authorization for that target even after revalidation.
- Commit each target's entire validated index without pathspec or `-a`, with the settled message and repository-native hook, filter, and signing effects.
- Commit authorization never authorizes any:
  - Root/agent-selected push/deploy/database/infrastructure mutation
  - destructive Git/filesystem work
  - implementation/scope/remediation changes outside the native commit operation
  - amend
  - history rewrite

## What must hold before committing

- Every evidence item the scenario requires is current.
- No active mutation owner, no merge/rebase/cherry-pick/revert sequencer, and no unresolved-index state.
- No known change intended for this commit left unstaged or untracked.
- Current `HEAD` and `git write-tree` equal the validated `head` and `tree`.

## Output

- The commit OID, or the failed requirement.
- The resulting `git status`, reported to the user.

# Contract: stop-loss

## Input

- The attempted correction and evidence of its effect on the defect.

## When stop-loss fires

- Stop-loss fires when evidence shows that the approach fails to address the cause or reproduces the defect elsewhere.

## What Root does when stop-loss fires

- Stop the failed approach and reconsider it before another correction.
- Change only to agent-instruction text -> keep the edits, explain the failure and propose a different approach to the user, then continue only as the user decides.

## Output

- Whether the approach failed and, if so, what needs reconsideration.

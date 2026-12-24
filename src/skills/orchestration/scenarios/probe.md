# Scenario: probe

## Which contract applies when

- Record or result of the action in a normal-product task -> contract `ledger`.

## Who runs the action and what authorizes it

- Root runs the action itself.
- Action and target the user neither instructed nor approved -> ask the user before running it.
- Action that cannot be reverted -> tell the user so and run it only after the user confirms, also when the user instructed it.

## What a probe is

- Probe = a temporary change to data, a file, a device, or another part of the environment, made for a practical test and reverted after it.

## Before a probe

- Record the question, the action, its target, and how the pre-state is restored: in the task ledger for a normal-product task, otherwise in the task scratch.
- Save the pre-state durably and check that it can be restored from what was saved.
- A hash, HEAD, index alone for unstaged bytes, or process-local copy is not usable recovery data.

## After a probe

- Record the literal result.
- Restore the pre-state, including the probe's reversible side effects.
- Confirm the restoration by observing the restored target.
- Never stage a probe's temporary changes.
- Restoration not confirmed -> affected work stays blocked.

## When the scenario ends

- Result recorded and, for a probe, restoration confirmed -> continue the task under the scenario the action interrupted.

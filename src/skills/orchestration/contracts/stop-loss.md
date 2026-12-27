# Contract: stop-loss

## Input

- An accepted finding or failed check, before its correction or a question to the user about it.
- The earlier corrections of the task and evidence of their effect on the defects.

## When stop-loss fires

- Judge the finding or failed check together with the earlier corrections of the same part of the solution, whatever their immediate causes.
- Stop-loss fires when together they show that the approach itself keeps producing defects, so that correcting this one leaves the next one to be found.
- Otherwise, including separate slips within an approach that is right -> does not fire.

## What Root does when stop-loss fires

- Stop the failed approach and reconsider it as a whole before another correction.
- Direct edit, or change only to agent-instruction text -> keep the edits, explain the failure and propose a different approach to the user, then continue only as the user decides.
- Change only to agent-instruction text, without an approach supported by evidence -> instead of proposing one, state to the user the approaches ruled out and the evidence against each.
- Direct edit other than a change only to agent-instruction text, whose revised approach needs design, or without an approach supported by evidence -> the proposal is the normal-product lifecycle.
- Other change -> the finding or failed check requires a plan correction with a reconsidered technical decision; its concern locators are those of the finding or failed check and of the earlier corrections.
- Advisor pass for that change that ends without an approach supported by evidence and requires no further evidence -> ask the user, stating the approaches ruled out and the evidence against each.

## How to ask the user about a revised approach

- State the revised approach, the decision it changes or adds, and why the current one cannot hold.
- Offer another option only when evidence shows that it ends the recurring defects.

## Output

- One line `<finding or failed check> | part: <part of the solution> | earlier corrections: <locators, or none> | <result>`.
- Stop-loss did not fire -> the result is `continue: <why the approach holds>`.
- Stop-loss fired -> the result is `stop-loss: <why the approach fails>`, and the line is stated to the user.
- Normal-product task -> each line goes into the ledger.
- Direct edit -> each line is stated to the user.
- Direct edit that becomes a normal-product task -> its lines go into the new ledger.

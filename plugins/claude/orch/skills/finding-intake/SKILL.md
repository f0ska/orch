---
name: finding-intake
description: Assess review and verification findings independently against the governing requirements and primary evidence.
---

# Finding intake

## FI1. Accepting a finding

- Before acting on a finding, check its claim against the applicable requirements and your own reading of the code, plan, specification or primary source.
- A reviewer’s confidence, classification and citations guide investigation but do not establish the defect.
- Finding claims a deviation from the task source or a gap in it -> check the claim against the whole task source, beyond the passages the finding cites, before accepting it or asking the user.
- Finding on a plan or implementation, in a case where one task-source passage states a general rule and another limits that rule or decides the case -> the limiting or deciding passage governs; following it is neither a deviation nor a gap.
- The review criteria require a reachable failure scenario -> verify it through entry points, guards and state transitions.
- Accept a finding when the evidence establishes it under the applicable review criteria or the user confirms it as correct.
- Otherwise -> distinguish evidence that refutes the claim from evidence still missing.

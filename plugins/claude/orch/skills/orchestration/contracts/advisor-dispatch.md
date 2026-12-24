# Contract: advisor dispatch

## Input

- The mode the scenario names: `design-source` or `design-consultation`.
- The designated plan: the design-ready skeleton or proposed plan before acceptance, the accepted plan after.
- The plan-selected repository/worktree, and the task ledger when the mode requires it.
- The findings or question the scenario passes: locators of accepted findings, or a bounded causal question with its current evidence.

## What a design invocation carries

- A design invocation identifies the exact plan and mode, known blocked user-owned decisions, and the locators of the findings it passes.
- The Advisor derives the open technical decisions from the designated plan, its task sources and the passed findings.
- The designated plan identifies the task sources and decision-bearing evidence the Advisor reads.
- Design invocation states facts with their locators.
- Root or reviewer judgment (fix idea, assessment of the existing design, preference to preserve it) -> include only as labeled `hypothesis` with its supporting evidence.
- Design invocation states requirements only from the user, designated task sources, accepted plan sections or listed conventions.

## Which Advisor runs the pass

- Design pass -> continue the Advisor that last edited the canonical plan, in the mode the pass requires, when all:
  - the assignment addresses no accepted finding whose correction changes the plan's design
  - the assignment is limited to clarifying the existing design or interpreting additional evidence for an existing question
  - no unresolved causal question remains
  - that Advisor can be continued
- Otherwise -> fresh `orch:advisor` in that mode.

## What each Advisor result authorizes

- `advisor READY` on a causal question may settle one supported mechanism and bounded correction recommendation.
- `advisor READY` on a causal question -> implementation ownership is selected separately.
- `advisor EVIDENCE REQUIRED` -> Root decides how to obtain the missing fact and obtains it.

## Output

- The edited plan, or the Advisor's `READY` or `EVIDENCE REQUIRED` result, with any user-owned questions and findings marked `user decision` it returned.

# Scenario: direct review

## Which contract applies when

- Review request -> contract `review`.
- Discovery beyond bounded inspection of exact known locators, outside a `brief review` -> contract `discovery`.
- User's commit authorization after a `READY` review without a brief of a live repository target -> contract `commit`.
- User's commit authorization after a `READY` review without a brief of a current or named-path target -> also authorizes staging exactly the reviewed paths before contract `commit`.

## What must hold before

- Committing -> a `READY` review without a brief of a live repository target, with `HEAD` unchanged since the review.
- Committing -> capture the candidate `head` and `tree` with `git rev-parse HEAD` and `git write-tree` after any authorized staging.
- Committing -> the entire change from candidate `head` to `tree` must be authorized for this commit.
- Committing -> compare the candidate change with the reviewed target by path, content and file mode under contract `root-authority` "When an implementation review still applies".
- Committing -> a new staged review under contract `review` if the staged change extends beyond the reviewed paths or the prior review no longer applies.
- Committing -> contract `commit` with the candidate `head` and `tree` for which Root confirmed the `READY` review applies.

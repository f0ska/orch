# Contract: external convention output

## Input

- In a Git repository: a `getConfluencePage` or `getConfluenceContent` output, or other supported external convention evidence available as a complete source and a scoped projection.

## What Root receives

- Root retains the scoped projection, source identity and provenance in task scratch.
- Tool output that names saved files of its complete result -> those files, in their place, are the retained full source.
- Otherwise -> Root retains the full source in task scratch.
- Reading saved files that a tool output names as its complete result satisfies an instruction to load the page online.
- After compaction, Root rereads the retained source and projection before relying on the evidence.

## How much of a source to read

- A source whose directives govern Root's session -> read it in full before continuing.
- Other sources -> decide relevance, scope and consumers from the projection, reading the full source where needed.

## Output

- The evidence read, with its saved paths and relevant locators.

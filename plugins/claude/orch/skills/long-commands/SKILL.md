---
name: long-commands
description: "Launching and waiting for shell commands that may run longer than 180 seconds (full test suites, static-analysis runs) as a subagent: background launch, waiting for the completion notification, reading the result."
---

# Long commands

## How the harness runs a long command

- Foreground Bash running longer than 180 seconds -> the harness moves it to the background, whatever its `timeout`.
- Background command -> the harness names its run ID and output file.
- Background command finishing while your turn continues -> the harness delivers its completion notification with a later tool result.
- Background command finishing after your turn has ended -> the harness delivers its completion notification as a new message.
- Process still running after the shell that launched it exits -> the harness does not track it and delivers no notification when it finishes.
- No tool call waits for a background command.
- Ending your turn with text keeps your run alive.
- Only `SubagentHandback` ends your run and delivers your result.

## How to launch and wait

- Command that may run longer than 180 seconds -> launch it with `run_in_background: true`.
- Command launched with `run_in_background: true` -> its shell exits only after all the work it started has finished.
- Foreground command moved to the background -> wait for it as for a background command.
- Own background command running and no work left that is independent of its result -> end your turn with the single line `Waiting for the completion notification.` and call no tool.
- Own background command running -> do not poll, `sleep`, loop, `tail --pid`, or check its process to wait for it.
- Do not select processes by command-line pattern.
- Assignment step needing a wall-clock time not yet reached -> launch no command that waits for that time.
- Assignment step needing a wall-clock time not yet reached -> reach its precondition through data your assignment lets you create or change; no such data -> report that step as not done, with the time it needs, and continue the rest.

## What to do on completion

- Completion notification received -> read the command's output file or the log the command wrote, then continue the assignment.

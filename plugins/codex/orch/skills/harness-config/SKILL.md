---
name: harness-config
description: "Change the agent harness's own settings when the user asks: name the scratch directory (.tmp.agent), globally or for a project, turn the plugin's update check on or off, and connect, change or disconnect an external review agent. Not for product configuration or the settings of Claude Code or Codex themselves."
---

# Harness config

## Where the settings are

- Harness config = `~/.config/orch/config.toml`, shared by Claude Code and Codex.
- Missing file or key -> the default applies.
- Never write harness settings into a project repository.

## How to change a setting

- Change only the keys the user's request names, creating the file when missing.
- After each change, run `python3 <plugin root>/scripts/harness-config.py check`.
- Failed check -> correct the config before finishing.
- Tell the user that a session started before the change keeps the previous settings its start hook stated until the next session start, clear, or compaction.

## Scratch directory

| Key | Meaning | Default |
|---|---|---|
| `[scratch] dir` | scratch name in every repository | `.tmp.agent` |
| `[projects."<path>"] scratch_dir` | scratch name in every repository at or under `<path>`, including linked worktrees elsewhere | `[scratch] dir` |

- Scratch name matches `^\.tmp\.[A-Za-z0-9_-]+$`; requested name that does not match -> tell the user the required form and ask for another name.
- `<path>` is absolute or starts with `~`.
- Linked worktree -> the `<path>` entries matching its main worktree apply.
- Several matching `<path>` entries -> the deepest one applies.
- Verify a scratch change with `python3 <plugin root>/scripts/harness-config.py scratch-name <worktree-root>`.
- Scratch name changed in the current session -> the new name replaces the one the start hook stated.
- Leave existing scratch directories in place: unfinished tasks keep their recorded paths.

## Update check

| Key | Meaning | Default |
|---|---|---|
| `[updates] check` | `true` or `false`: whether a released plugin asks its repository for the latest release, at most once a day in each harness, and announces a newer one at session start | `true` |

- Plugin installed from a local build has no version -> it checks for no updates, whatever `[updates] check` says.

## External review

### What can be configured

- Each harness has its own external review table: `[claude.external_review]` for Claude Code, `[codex.external_review]` for Codex.
- User names no harness -> change the table of the harness this session runs in.

| Key in the external review table | Value |
|---|---|
| `agent` | name of the user's agent, `<plugin>:<name>` for an agent from a plugin |
| `design` | mode for the design review of a plan |
| `final` | mode for the final review of a normal-product task |
| `spec` | mode for the review of a spec-clarification draft |

- Mode `replace` -> the external review runs in place of the internal one.
- Mode `add` -> both reviews run.
- Key `design`, `final` or `spec` absent -> only the internal review runs.
- External review failed or its agent is missing -> the internal review runs in its place.
- Disconnecting external review -> remove the external review table.

### How to connect an agent

- The user owns the agent and the way it obtains a review; the harness supplies neither.
- User names an existing agent -> check it against "What the agent must do" before writing the config.
- User asks to create the agent -> ask which reviewer it calls when the request does not say, then write it to `~/.claude/agents/<name>.md` for Claude Code or `~/.codex/agents/<name>.toml` for Codex.
- Codex agent name never starts with `orch-`.
- Tell the user that the agent sends repository content to the reviewer it calls.
- User has not named the review kinds to enable -> ask which kinds and modes.
- Verify the connection with `python3 <plugin root>/scripts/harness-config.py external-review <claude|codex>`.

### What the agent must do

- Accept `mode=design|final|spec`, `cwd=<absolute path>`, and `review_brief=<absolute path>`.
- Pass the content of `review_brief` to the reviewer as its complete request.
- Give the reviewer read access to `cwd` and to the files the brief names.
- Change nothing in `cwd` except new files next to `review_brief`.
- Obtained review -> return `external-review: ok` as the first line, then the review text unchanged.
- Fact the user must know about an obtained review, such as a fallback model -> put it after `external-review: ok` on the first line.
- Review not obtained for any reason -> return `external-review: failed <reason>` as the first line.
- Never write the review itself in place of the reviewer it calls.
- Return only after the review has finished.

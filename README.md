# orch

An orchestration plugin for Claude Code and Codex. The main session agent, called Root, routes each task, hands
design, implementation, checks and review to separate agents, and stays responsible for the result.

Both packages are built from one set of sources; they differ only where the two harnesses do.

## Install

Needs `git`, `python3` 3.11 or newer, `jq`, and `claude`, `codex` or both on `PATH`.

```bash
./install.sh               # install, or update after changing src/ or pulling
./install.sh --uninstall   # remove everything it installed
```

- Claude Code reads the package in place, so keep this folder where it is. Every build takes effect in new sessions.
- Codex gets a copy, and the five agents go to `~/.codex/agents/orch-*.toml`.
- Codex runs the plugin's hooks only after you trust them, and again after every update that changes the plugin.
  Start `codex` and answer "Hooks need review". Until then sessions start without the harness rules; `codex exec`
  does so without a warning.

The plugin holds no personal policy. Whether agents may commit, push, use `sudo` or connect over SSH belongs in your
own `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`. Such permission reaches only Root: subagents never commit or push.

## Settings

Optional file `~/.config/orch/config.toml`, shared by both harnesses. The `harness-config` skill edits it on request.

```toml
[scratch]
dir = ".tmp.agent"                 # directory for plans, briefs and logs in each repository; this is the default

[projects."~/work"]
scratch_dir = ".tmp.work"          # another name for the repositories under a path

[claude.external_review]           # off without this table; [codex.external_review] does the same for Codex
agent = "my-reviewer"              # an agent you provide; the plugin contains none
design = "replace"                 # instead of the internal review
final = "add"                      # next to the internal review
spec = "add"
```

When the external review fails, the internal reviewer does the work.

## Architecture

### Start of a session

| Event | What the hook gives |
|---|---|
| Session start, Root | `agent-boundaries`, the scratch directory, the glossary, and the instruction to load `orchestration` |
| Subagent start, every subagent | `agent-boundaries` and the scratch directory |
| After compaction, Root | the same as at the start, and the re-entry instruction |
| After compaction, subagent | Claude Code: `agent-boundaries` and the instruction to reread its inputs; Codex runs no hook here |

### Layers of the `orchestration` skill

```text
SKILL.md        chooses the scenario and names the contracts every task follows
scenarios/*.md  which contract applies when, what must hold first, when the scenario ends
contracts/*.md  input, rules and output of one operation
glossary.md     shared terms
```

References go only downward, except that a scenario may name another one as its exit. Agents and method skills never refer to `orchestration`. `tools/check.py` enforces this.

### Scenarios

| Request | Scenario |
|---|---|
| A question, diagnosis or audit | `non-mutating` |
| A change without dependent steps or architectural effect, or only to agent instructions | `direct-edit`: Root edits, then checks and review |
| A change with dependent steps, new or changed architecture, or integration into it | `normal-product`: planning, implementation, acceptance |
| A verdict on an existing change | `direct-review` |
| Readiness of a ticket's specification | `spec-clarification` |
| Merge, rebase, cherry-pick, revert | `git-operation` |
| A diagnostic or recovery action that changes state | `probe` |

### Agents

Named `orch:<name>` in Claude Code and `orch-<name>` in Codex.

| Agent | Work |
|---|---|
| `advisor` | designs the solution and edits the plan |
| `explorer` | finds facts in the repository and public sources, read-only |
| `worker` | implements one accepted slice or correction and stages it |
| `verifier` | runs the named checks and reports each result |
| `reviewer` | reviews changes, plans and specification drafts, read-only |

### A `normal-product` task

```text
planning        Root or advisor designs -> design review -> accepted plan
implementation  Root (small slices) or worker -> staged changes
acceptance      verifier and reviewer on the same staged state
                  finding or failed check -> correction in implementation
                  new scope               -> planning
                ready -> commit, only with the user's authorization
```

The plan and the ledger live in the scratch directory, so a task survives compaction.

### Method skills

The other skills describe how to do the work: planning, design, review, testing, diagnosis, merge conflicts, writing
agent instructions, auditing them. Project conventions override these methods, but not the orchestration contracts.

## Development

```text
src/plugin.toml   plugin name, agents, and the skills of each package
src/skills/       skills
src/agents/       one shared body per agent; model and tools for each harness in agents.toml
src/hooks/        the start hook
src/scripts/      settings and scratch helpers used by the packaged texts
tools/build.py    writes the packages and marketplace manifests; the result is ignored by Git on main
tools/check.py    builds, then checks the packages and installs both in isolated profiles
```

- Write skill and agent names short and in backticks, such as `` `testing` ``; the build adds the prefix.
- Text for one harness goes between `<!-- harness: codex -->` and `<!-- /harness -->`.
- Run `python3 tools/check.py` after every change. It needs both `claude` and `codex`, and uses neither credentials
  nor your live configuration, but its build takes effect in new Claude Code sessions when the plugin is installed
  from this folder.

A push to `main` runs the checks on GitHub and publishes the packages to the branch `release`.

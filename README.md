# orch

An orchestration plugin for Claude Code and Codex. The main session agent, called Root, routes each task, hands
design, implementation, checks and review to separate agents, and stays responsible for the result.

Both packages are built from one set of sources; they differ only where the two harnesses do.

## Install

Needs `git`, `python3` 3.11 or newer, `jq`, and `claude`, `codex` or both on `PATH`.

Claude Code:

```bash
claude plugin marketplace add f0ska/orch@release
claude plugin install orch@orch
```

Codex:

```bash
codex plugin marketplace add f0ska/orch@release
codex plugin add orch@orch
```

Then start `codex` and answer "Hooks need review": Codex runs the plugin's hooks only after you trust them, and again
after every update. Until then sessions start without the harness rules; `codex exec` does so without a warning. The
first trusted start puts the five agents into the Codex home, `~/.codex/agents/orch-*.toml`; restart Codex to use them.
Every `orch-*.toml` there belongs to the plugin, which overwrites or removes it, so name your own agents differently.

### Update

At session start the plugin tells you when a newer release exists, and how to install it.

| | Claude Code | Codex |
|---|---|---|
| Automatically | after you turn on auto-update for `orch` in `/plugin`, tab Marketplaces | at start |
| By hand | `claude plugin update orch@orch` | `codex plugin marketplace upgrade orch` |
| Afterwards | restart open sessions | start `codex`, trust the hooks, restart it when it says that the agents were updated |

For this the plugin asks GitHub for its latest release, at most once a day from each harness. The request says nothing
about you, your projects or the installed version. `[updates] check = false` turns it off, see Settings.

### Remove

```bash
claude plugin uninstall orch@orch
claude plugin marketplace remove orch

codex plugin remove orch@orch
codex plugin marketplace remove orch
rm ~/.codex/agents/orch-*.toml
```

### Personal policy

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

[updates]
check = false                      # no question to GitHub about new releases; the default is true
```

When the external review fails, the internal reviewer does the work.

## Architecture

### Start of a session

| Event | What the hook gives |
|---|---|
| Session start, Root | `agent-boundaries`, the scratch directory, the glossary, and the instruction to load `orchestration` |
| Session start except after compaction, the user | a message about a newer release, an invalid settings file or updated Codex agents |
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
src/agents/       one shared body per agent; model and effort for each harness in agents.toml
src/hooks/        the start hooks: context for the agents, messages for the user
src/scripts/      settings, scratch, update check and Codex agents, used by the hooks and the packaged texts
tools/build.py    writes the packages and marketplace manifests; the result is ignored by Git on master
tools/check.py    builds, then checks the packages and installs both in isolated profiles
```

The rules for changing the sources, checking and installing them are in `AGENTS.md`; agents read it on their own.

To work with your own build, install it from a clone:

```bash
./install.sh               # install, or update after changing src/ or pulling
./install.sh --uninstall   # remove everything it installed
```

Remove an installation from GitHub first; both use the name `orch`. Claude Code reads the build in place, so keep the
folder where it is; every build takes effect in new sessions. Codex gets a copy. Such a build has no version and checks
for no updates.

### Release

A push to `master` only runs the checks on GitHub. A pushed tag publishes a release; tag the current `master` once its
checks have passed:

```bash
git tag v0.2.0
git push origin v0.2.0
```

GitHub runs the checks, builds the packages with that version, puts them on the branch `release`, and publishes a
GitHub release with the list of commits and an archive. The version lives only in the tag and must be greater than the
previous one. If the run fails halfway, rerun it.

## License

MIT, see `LICENSE`. Some skills derive from other work, see `NOTICE.md`.

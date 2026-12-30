# Working on the orch plugin

This repository is the only source of the harness that runs in Claude Code and Codex. What the plugin does for its user: `README.md`.

## Source layout

```text
src/plugin.toml   plugin name, agents, and the skills of each package
src/skills/       skills
src/agents/       one shared body per agent; model and effort for each harness in agents.toml
src/assets/       the icon named in both plugin manifests
src/hooks/        the start hooks: context for the agents, messages for the user
src/scripts/      settings, scratch, update check and Codex agents, used by the hooks and the packaged texts
tools/build.py    writes the packages and marketplace manifests; the result is ignored by Git on master
tools/check.py    builds, then checks the packages and installs both in isolated profiles
tools/session-audit.py  lists places worth reading in recorded Claude Code sessions, for harness audits
```

### What the start hooks give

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

- References go only downward, except that a scenario may name another one as its exit.
- Agents and method skills never refer to `orchestration`.
- `tools/check.py` enforces both.

## Where to change what

- Harness rule, skill, agent or start hook -> edit `src/`.
- Files under `plugins/`, `.claude-plugin/`, `.agents/`, the installed plugin copies and `~/.codex/agents/orch-*.toml` are generated -> never edit them.
- User's personal policy (commit consent, push, `sudo`, SSH, languages) -> `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`, never `src/`.
- Added, renamed or removed skill or agent -> update `src/plugin.toml`; agent -> also `src/agents/agents.toml`.

## How to write the sources

- Skill or agent name in a source text -> short name in backticks; the build adds the prefix.
- Script in a skill or agent text -> `<plugin root>/scripts/<file>`.
- Both packages share every text, except where a harness mechanism or a provider's own behavior requires a difference.
- Text required for one harness only -> put it between `<!-- harness: claude -->` or `<!-- harness: codex -->` and `<!-- /harness -->`.
- New difference between the packages -> `tools/checks/packages.py` permits exactly that difference; extend its code when no existing entry fits.
- Agent metadata lists neither allowed nor denied tools.
- Plugin version comes only from the release tag; nothing under `src/` holds one.
- No private project, company, page or host name in the repository.

## How to check and deliver a change

- Every change under `src/` or `tools/`, or to `install.sh` -> `python3 tools/check.py` passes; it needs both `claude` and `codex`.
- Plugin installed by `./install.sh` -> `tools/check.py` and `tools/build.py` rewrite the package that Claude Code reads in place, and Claude Code uses the uncommitted sources at once: new sessions fully, open sessions in every subagent and file they read afterwards.
- `./install.sh` changes the user's live harness -> run it only when the user agreed.
- After `./install.sh` -> ask the user to start `codex` and trust the plugin's hooks, and tell them that until then Codex runs without the harness rules.
- After a rebuild or `./install.sh` -> tell the user to restart open sessions.

## How to release

- Release = a pushed tag `vX.Y.Z` on the current `master`, greater than the previous one; GitHub then builds and publishes both packages with that version.
- Tag -> only after the GitHub checks of that `master` commit passed.
- Release run failed halfway -> rerun it.

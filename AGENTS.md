# Working on the orch plugin

This repository is the only source of the harness that runs in Claude Code and Codex. Architecture and source layout: `README.md`.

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
- Release = a tag `vX.Y.Z` on `master`, pushed as `README.md` "Release" describes.

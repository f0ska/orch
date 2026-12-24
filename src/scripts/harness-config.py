#!/usr/bin/env python3
"""Reads the user's harness config: ~/.config/orch/config.toml. No file or key -> defaults.

Usage:
  harness-config.py scratch-name <worktree-root>   prints the harness scratch directory name of that repository
  harness-config.py external-review <harness>      prints "agent=<name> <kind>=<mode> ..."; nothing when not configured
  harness-config.py update-check                   validates the whole file, then prints whether the plugin checks for updates: true or false
  harness-config.py check                          validates the whole file
Exit 2 with one line on stderr: the config is unreadable or holds an invalid value.
Only check prints that line whole; the other commands feed the start hooks and cut it to DIAGNOSTIC_LIMIT bytes.
"""
import re
import subprocess
import sys
import tomllib
from pathlib import Path

DEFAULT_SCRATCH = ".tmp.agent"
# The scratch directory gets a .gitignore holding "*", so its name must never match a source directory.
SCRATCH_RE = re.compile(r"\.tmp\.[A-Za-z0-9_-]+")
AGENT_RE = re.compile(r"[A-Za-z0-9_-]+(:[A-Za-z0-9_-]+)?")
KINDS = ("design", "final", "spec")
MODES = ("replace", "add")
HARNESSES = ("claude", "codex")
DIAGNOSTIC_LIMIT = 500


class ConfigError(Exception):
    pass


def config_path():
    return Path.home() / ".config" / "orch" / "config.toml"


def load():
    try:
        with open(config_path(), "rb") as f:
            return tomllib.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise ConfigError(f"cannot read: {' '.join(str(exc).split())}")


def table(parent, key, where, allowed=None):
    value = parent.get(key, {})
    if not isinstance(value, dict):
        raise ConfigError(f"{where} must be a table")
    unknown = sorted(set(value) - set(allowed)) if allowed else []
    if unknown:
        raise ConfigError(f"unknown key {unknown[0]!r} in {where}")
    return value


def scratch_value(value, where):
    if not isinstance(value, str) or not SCRATCH_RE.fullmatch(value):
        raise ConfigError(f"{where} must match {SCRATCH_RE.pattern}, got {value!r}")
    return value


def scratch_settings(config):
    default = scratch_value(table(config, "scratch", "[scratch]", ("dir",)).get("dir", DEFAULT_SCRATCH), "[scratch] dir")
    overrides = {}
    projects = table(config, "projects", "[projects]")
    for key in projects:
        where = f"[projects.{key!r}]"
        try:
            path = Path(key).expanduser()
        except RuntimeError:
            path = Path(key)
        if not path.is_absolute():
            raise ConfigError(f"{where} must name an absolute or ~ path")
        project = table(projects, key, where, ("scratch_dir",))
        if "scratch_dir" in project:
            overrides[path.resolve()] = scratch_value(project["scratch_dir"], f"{where} scratch_dir")
    return default, overrides


def main_worktree(root):
    """A linked worktree may live anywhere, so its settings follow the repository's main worktree."""
    out = subprocess.run(["git", "-C", root, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         capture_output=True, text=True)
    common = Path(out.stdout.strip()) if out.returncode == 0 and out.stdout.strip() else None
    return common.parent if common and common.name == ".git" else Path(root)


def scratch_name(config, root):
    default, overrides = scratch_settings(config)
    main = main_worktree(root).resolve()
    return next((overrides[path] for path in (main, *main.parents) if path in overrides), default)


def external_review(config, harness):
    where = f"[{harness}.external_review]"
    section = table(table(config, harness, f"[{harness}]", ("external_review",)), "external_review", where, ("agent", *KINDS))
    if not section:
        return ""
    agent = section.get("agent")
    if not isinstance(agent, str) or not AGENT_RE.fullmatch(agent):
        raise ConfigError(f"{where} agent must name an agent, got {agent!r}")
    enabled = [(kind, section[kind]) for kind in KINDS if kind in section]
    for kind, mode in enabled:
        if mode not in MODES:
            raise ConfigError(f"{where} {kind} must be one of {', '.join(MODES)}, got {mode!r}")
    return " ".join([f"agent={agent}", *(f"{kind}={mode}" for kind, mode in enabled)]) if enabled else ""


def update_check(config):
    enabled = table(config, "updates", "[updates]", ("check",)).get("check", True)
    if not isinstance(enabled, bool):
        raise ConfigError(f"[updates] check must be true or false, got {enabled!r}")
    return enabled


def validate(config):
    table({"config": config}, "config", "the config", ("scratch", "projects", "updates", *HARNESSES))
    scratch_settings(config)
    update_check(config)
    for harness in HARNESSES:
        external_review(config, harness)


def main(argv):
    if len(argv) == 2 and argv[0] == "scratch-name":
        print(scratch_name(load(), argv[1]))
    elif len(argv) == 2 and argv[0] == "external-review" and argv[1] in HARNESSES:
        line = external_review(load(), argv[1])
        if line:
            print(line)
    elif argv == ["update-check"]:
        config = load()
        validate(config)
        print("true" if update_check(config) else "false")
    elif argv == ["check"]:
        validate(load())
        print(f"{config_path()}: {'valid' if config_path().exists() else 'absent, defaults apply'}")
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except ConfigError as error:
        diagnostic = f"{config_path()}: {error}"
        if sys.argv[1] != "check":
            diagnostic = diagnostic.encode(errors="backslashreplace")[:DIAGNOSTIC_LIMIT].decode(errors="ignore")
        print(diagnostic, file=sys.stderr)
        sys.exit(2)

#!/usr/bin/env python3
"""Makes the plugin's agents in the Codex home equal to the agents of this package, because a Codex plugin cannot
register agents.

Usage: sync-codex-agents.py
Codex home: $CODEX_HOME, or .codex in the user's home. Every orch-*.toml directly in its directory agents belongs to
the plugin; no other entry is touched.
Prints a message for the user when it changed something. Exit 1 with a message on stderr: the update is not possible.
"""
import os
import sys
import tempfile
from pathlib import Path

PACKAGED = Path(__file__).resolve().parents[1] / "agents"
AGENT_FILES = "orch-*.toml"


def replace(path, content):
    # Codex reads every *.toml in the directory as an agent, so the temporary name has another suffix.
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".orch-", suffix=".tmp")
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(content)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise


def has_content(path, content):
    try:
        return path.read_bytes() == content
    except OSError:
        return False


def sync(directory):
    """Yields each path it has changed. Another start may do the same work at the same time."""
    packaged = {path.name: path.read_bytes() for path in sorted(PACKAGED.glob(AGENT_FILES))}
    if not packaged:
        raise FileNotFoundError(f"no {AGENT_FILES} in {PACKAGED}")
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in packaged.items():
        path = directory / name
        if not has_content(path, content):
            replace(path, content)
            yield path
    for path in sorted(directory.glob(AGENT_FILES)):
        if path.name not in packaged:
            path.unlink(missing_ok=True)
            yield path


def main(argv):
    if argv:
        print(__doc__, file=sys.stderr)
        return 2
    directory = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "agents"
    changed, failure = [], None
    try:
        for path in sync(directory):
            changed.append(path)
    except OSError as error:
        failure = error
    if changed:
        print(f"orch: agents in {directory} were updated. Restart Codex to use them.")
    if failure:
        print(f"orch: cannot update the agents in {directory}: {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

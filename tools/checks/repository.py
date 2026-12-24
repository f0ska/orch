"""The repository under check, its two packages, and isolated command execution."""
import os
import re
import subprocess
import tempfile
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src"
PLUGIN = tomllib.loads((SRC / "plugin.toml").read_text(encoding="utf-8"))
AGENTS = tuple(PLUGIN["agents"])
FRONTMATTER_RE = re.compile(r"---\n(.*?)\n---\n(.*)", re.DOTALL)


class CheckFailure(Exception):
    pass


class Package:
    def __init__(self, harness, agent_prefix):
        self.harness = harness
        self.agent_prefix = agent_prefix
        self.root = REPO / "plugins" / harness / "orch"
        self.skills = (*PLUGIN["skills"]["shared"], *PLUGIN["skills"][harness])

    def files(self):
        """Path inside the package -> text."""
        return {path.relative_to(self.root).as_posix(): path.read_text(encoding="utf-8")
                for path in sorted(self.root.rglob("*")) if path.is_file()}

    def agent(self, name):
        """Metadata and body of a packaged agent."""
        if self.harness == "codex":
            metadata = tomllib.loads((self.root / f"agents/orch-{name}.toml").read_text(encoding="utf-8"))
            return metadata, metadata.pop("developer_instructions", "")
        return split_frontmatter((self.root / f"agents/{name}.md").read_text(encoding="utf-8"))


def split_frontmatter(text):
    """Top-level keys, with a block list as a list, and the text after the frontmatter."""
    match = FRONTMATTER_RE.fullmatch(text)
    if not match:
        raise CheckFailure(f"no frontmatter in: {text[:80]!r}")
    metadata = {}
    for line in match[1].splitlines():
        if line.startswith("  - "):
            metadata[key].append(line[4:])
        else:
            key, _, value = line.partition(":")
            value = value.strip()
            metadata[key] = value.strip('"').replace('\\"', '"') if value else []
    return metadata, match[2]


CLAUDE = Package("claude", "orch:")
CODEX = Package("codex", "orch-")
PACKAGES = (CLAUDE, CODEX)


def temporary_directory():
    # A harness process may still write its state while the directory is removed.
    return tempfile.TemporaryDirectory(prefix="orch-check-", ignore_cleanup_errors=True)


def run(command, home, cwd, *, stdin=None, environment=None):
    """Runs a command that sees only PATH, a temporary HOME and the given environment; returns its stdout."""
    try:
        result = subprocess.run(
            command, cwd=cwd, env={"PATH": os.environ["PATH"], "HOME": str(home), "LANG": "C.UTF-8", **(environment or {})},
            capture_output=True, text=True, encoding="utf-8", timeout=60,
            **({"stdin": subprocess.DEVNULL} if stdin is None else {"input": stdin}))
    except subprocess.TimeoutExpired as error:
        raise CheckFailure(f"{command}: no result in {error.timeout} s") from error
    if result.returncode:
        raise CheckFailure(f"{command}: exit {result.returncode}\n{result.stdout[-2000:]}{result.stderr[-2000:]}")
    return result.stdout


def git_repository(path):
    path.mkdir(parents=True)
    run(["git", "init", "-q"], path, path)
    return path

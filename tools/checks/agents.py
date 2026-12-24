"""Runs the start handlers on Codex homes in different states and checks the agents and messages they leave."""
import json
from pathlib import Path

from .hooks import outputs, write_config
from .packages import build
from .repository import CLAUDE, CODEX, temporary_directory

NEWER = "0.10.0"
OWN = {"own.toml": b"own", "orch-notes.md": b"own"}


def agent_files(directory):
    return {path.name: path.read_bytes() for path in directory.iterdir()} if directory.is_dir() else None


class Start:
    """Starts of one package with one HOME; codex_home None leaves CODEX_HOME unset."""

    def __init__(self, plugin_root, home, codex_home=None):
        self.plugin_root = plugin_root
        self.home = home
        self.environment = {"CODEX_HOME": str(codex_home)} if codex_home else {}
        self.agents = (codex_home or home / ".codex") / "agents"
        home.mkdir()

    def __call__(self, source="startup", **fields):
        """The contexts and the messages of a start."""
        found = outputs("SessionStart", {"source": source, **fields}, self.plugin_root, self.home, self.home,
                        environment=self.environment)
        return ([output for output in found if "systemMessage" not in output],
                [output["systemMessage"] for output in found if "systemMessage" in output])


def check_states(plugin_root, directory):
    errors = []
    packaged = agent_files(plugin_root / "agents")
    start = Start(plugin_root, directory / "home", directory / "codex")
    agents = start.agents

    def expect(name, messages, parts, files):
        """One message with all the parts, or none without parts."""
        if len(messages) != bool(parts) or not all(part in message for message in messages for part in parts):
            errors.append(f"{name}: no single message with {parts} in {messages}")
        if (found := agent_files(agents)) != files:
            errors.append(f"{name}: wrong files or content in {sorted(found or ())}")

    updated = (str(agents), "Restart Codex")
    failed = (str(agents), "cannot update", "Permission denied")

    expect("compact", start("compact")[1], (), None)
    expect("subagent", start(agent_id="a1")[1], (), None)
    contexts, messages = start()
    expect("absent directory", messages, updated, packaged)

    for name, content in OWN.items():
        (agents / name).write_bytes(content)
    current = {**packaged, **OWN}
    agents.chmod(0o555)
    expect("current read-only directory", start()[1], (), current)
    agents.chmod(0o755)

    (agents / "orch-former.toml").write_text("", encoding="utf-8")
    expect("agent removed from the package", start("resume")[1], updated, current)

    (agents / "orch-worker.toml").write_bytes(b"old")
    agents.chmod(0o555)
    found, messages = start("fork")
    expect("unwritable directory", messages, failed, {**current, "orch-worker.toml": b"old"})
    if found != contexts:
        errors.append("unwritable directory: the contexts changed")
    state = start.home / "plugin-data/update-check.json"
    state.parent.mkdir(exist_ok=True)
    state.write_text(json.dumps({"attempted": 0, "latest": NEWER}), encoding="utf-8")
    expect("unwritable directory and a newer version", start()[1], (*failed, NEWER),
           {**current, "orch-worker.toml": b"old"})
    agents.chmod(0o755)
    write_config(start.home, "[updates]\ncheck = false\n")
    expect("outdated agent with the update check off", start()[1], updated, current)

    (agents / "orch-worker.toml").write_bytes(b"old")
    (plugin_root / "scripts/update-check.py").unlink()
    expect("outdated agent and a failed update check", start()[1], updated, current)
    return errors


def check():
    with temporary_directory() as directory:
        directory = Path(directory).resolve()
        build(directory / "orch", "--version", "0.9.0")
        errors = check_states(directory / "orch/plugins/codex/orch", directory)

        default = Start(CODEX.root, directory / "default")
        default()
        if agent_files(default.agents) != agent_files(CODEX.root / "agents"):
            errors.append("package without a version, default directory: the packaged agents are not there")

        for codex_home in (None, directory / "codex-of-claude"):
            claude = Start(CLAUDE.root, directory / f"claude-{bool(codex_home)}", codex_home)
            if claude()[1] or claude.agents.parent.exists():
                errors.append("the Claude package shows a message or creates a Codex directory")
        return errors

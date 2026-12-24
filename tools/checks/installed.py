"""Installs each package into a temporary harness configuration and starts the harness against the stub model."""
import json
import re
import shutil
from contextlib import contextmanager
from pathlib import Path

from .agents import agent_files
from .contexts import ROOT_INTRODUCTION, boundaries_context, root_context, scratch_line
from .packages import build
from .repository import CLAUDE, CODEX, REPO, git_repository, run, temporary_directory
from .stub_model import stub_model

SPAWNED_AGENT = "explorer"


class Isolation:
    def __init__(self, directory):
        self.home = directory / "home"
        self.claude = directory / "claude"
        self.codex = directory / "codex"
        for path in (self.home, self.claude, self.codex):
            path.mkdir()
        self.repository = git_repository(directory / "repository")

    def run(self, *command, **environment):
        return run(command, self.home, self.repository, environment={
            "CLAUDE_CONFIG_DIR": str(self.claude), "CODEX_HOME": str(self.codex), **environment})


@contextmanager
def isolation():
    with temporary_directory() as directory:
        yield Isolation(Path(directory).resolve())


def check_claude_validation():
    with isolation() as isolated:
        for target in (REPO, CLAUDE.root):
            isolated.run("claude", "plugin", "validate", str(target))
    return []


def check_claude():
    with isolation() as isolated, stub_model(CLAUDE.agent_prefix + SPAWNED_AGENT) as (url, requests):
        isolated.run("claude", "plugin", "marketplace", "add", str(REPO))
        isolated.run("claude", "plugin", "install", "orch@orch")
        isolated.run("claude", "-p", "Start.", ANTHROPIC_BASE_URL=url, ANTHROPIC_API_KEY="stub",
                     CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
        return start_errors(CLAUDE, requests, isolated.repository)


def check_codex():
    with isolation() as isolated, stub_model(CODEX.agent_prefix + SPAWNED_AGENT) as (url, requests):
        isolated.run("codex", "plugin", "marketplace", "add", str(REPO))
        isolated.run("codex", "plugin", "add", "orch@orch")
        prompt = "\n".join(strings(json.loads(isolated.run("codex", "debug", "prompt-input", "Start."))))
        listed = set(re.findall(r"^- (orch:[\w-]+):", prompt, re.MULTILINE))
        errors = [f"skill list of Codex and the package differ in {name}"
                  for name in sorted(listed ^ {f"orch:{name}" for name in CODEX.skills})]
        provider = f'{{name="stub",base_url="{url}/v1",wire_api="responses"}}'

        def start():
            # Codex skips the hooks of a plugin the user has not trusted.
            isolated.run("codex", "exec", "--dangerously-bypass-hook-trust", "-c", 'model_provider="stub"',
                         "-c", f"model_providers.stub={provider}", "Start.")

        start()  # its hook installs the agents, which Codex reads only at the next start
        if agent_files(isolated.codex / "agents") != agent_files(CODEX.root / "agents"):
            errors.append("the first start did not install the packaged agents")
        requests.clear()
        start()
        return errors + start_errors(CODEX, requests, isolated.repository)


def check_version():
    """Both harnesses install the packages built with a version and report it."""
    with isolation() as isolated:
        output = isolated.home / "orch"
        build(output, "--version", "1.2.3")
        for target in (output, output / "plugins/claude/orch"):
            isolated.run("claude", "plugin", "validate", str(target))
        for command, install in (("claude", "install"), ("codex", "add")):
            isolated.run(command, "plugin", "marketplace", "add", str(output))
            isolated.run(command, "plugin", install, "orch@orch")
        claude = json.loads(isolated.run("claude", "plugin", "list", "--json"))
        codex = json.loads(isolated.run("codex", "plugin", "list", "--json"))["installed"]
        reported = {"claude": [plugin["version"] for plugin in claude if plugin["id"] == "orch@orch"],
                    "codex": [plugin["version"] for plugin in codex if plugin["pluginId"] == "orch@orch"]}
        return [f"{harness} reports the versions {versions}" for harness, versions in reported.items()
                if versions != ["1.2.3"]]


def check_installer():
    """install.sh in a copy of the sources: install, update after a source change, and removal."""
    with isolation() as isolated:
        copy = isolated.home / "orch"
        for name in ("src", "tools"):
            shutil.copytree(REPO / name, copy / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("install.sh", "LICENSE", "NOTICE.md"):
            shutil.copy2(REPO / name, copy)
        agents = isolated.codex / "agents"
        agents.mkdir()
        (agents / "own.toml").write_text("", encoding="utf-8")
        expected = {"own.toml", *(path.name for path in (CODEX.root / "agents").iterdir())}

        errors = []

        def install(*options):
            output = isolated.run(str(copy / "install.sh"), *options)
            if ("Trust all and continue" in output) == bool(options):
                errors.append(f"install.sh {options}: wrong presence of the hook trust instruction")
            claude = json.loads(isolated.run("claude", "plugin", "list", "--json"))
            codex = json.loads(isolated.run("codex", "plugin", "list", "--json"))
            return (any(plugin["id"] == "orch@orch" and plugin["enabled"] for plugin in claude),
                    any(plugin["pluginId"] == "orch@orch" and plugin["enabled"] for plugin in codex["installed"]),
                    {path.name for path in agents.iterdir()})

        if (state := install()) != (True, True, expected):
            errors.append(f"after the installation: {state}")

        added = "Line added by the installer check."
        for path in (copy / "src/skills/testing/SKILL.md", copy / "src/agents/worker.md"):
            path.write_text(path.read_text(encoding="utf-8") + f"\n{added}\n", encoding="utf-8")
        (agents / "orch-former.toml").write_text("", encoding="utf-8")
        if (state := install()) != (True, True, expected):
            errors.append(f"after the update: {state}")
        updated = [agents / "orch-worker.toml", *isolated.codex.glob("plugins/cache/orch/orch/*/skills/testing/SKILL.md"),
                   copy / "plugins/claude/orch/skills/testing/SKILL.md"]
        if len(updated) != 3 or not all(added in path.read_text(encoding="utf-8") for path in updated):
            errors.append(f"the update did not reach each of {[str(path) for path in updated]}")

        # An unrelated broken marketplace must not stop the removal; Codex cannot list anything while it is configured.
        broken = f'\n[marketplaces.other]\nsource_type = "local"\nsource = "{isolated.home}/absent"\n'
        config = isolated.codex / "config.toml"
        config.write_text(config.read_text(encoding="utf-8") + broken, encoding="utf-8")
        isolated.run(str(copy / "install.sh"), "--uninstall")
        config.write_text(config.read_text(encoding="utf-8").replace(broken.strip(), ""), encoding="utf-8")
        for attempt in ("the removal", "a second removal"):
            if (state := install("--uninstall")) != (False, False, {"own.toml"}):
                errors.append(f"after {attempt}: {state}")
            for command in ("claude", "codex"):
                if "orch" in isolated.run(command, "plugin", "marketplace", "list", "--json"):
                    errors.append(f"after {attempt}: {command} still has the marketplace")
        return errors


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from strings(item)


def start_errors(package, requests, repository):
    """Every model request must hold, whole, the contexts of the agent that sent it."""
    agent_body = package.agent(SPAWNED_AGENT)[1].strip()
    scripts = {path.name for path in (package.root / "scripts").iterdir()}
    errors, senders = [], set()
    for request in requests:
        text = "\n".join(strings(request))
        sender = SPAWNED_AGENT if agent_body in text else "Root"
        senders.add(sender)
        plugin_roots = set(re.findall(r"^Plugin root: (.+)$", text, re.MULTILINE))
        if len(plugin_roots) != 1:
            errors.append(f"request of {sender} names {len(plugin_roots)} plugin roots")
            continue
        plugin_root = Path(plugin_roots.pop())
        if not all((plugin_root / "scripts" / name).is_file() for name in scripts):
            errors.append(f"request of {sender}: no packaged scripts under {plugin_root}")
        if boundaries_context(package, plugin_root, scratch_line(repository)) not in text:
            errors.append(f"request of {sender} lacks the whole boundaries context")
        if sender == "Root" and root_context(package) not in text:
            errors.append("request of Root lacks the whole Root context")
        if sender != "Root" and ROOT_INTRODUCTION in text:
            errors.append(f"request of {sender} holds the Root context")
    errors += [f"no model request of {sender}" for sender in ("Root", SPAWNED_AGENT) if sender not in senders]
    return sorted(set(errors))

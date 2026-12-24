"""Installs each package into a temporary harness configuration and starts the harness against the stub model."""
import json
import re
import shutil
from contextlib import contextmanager
from pathlib import Path

from .contexts import ROOT_INTRODUCTION, boundaries_context, root_context, scratch_line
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
        shutil.copytree(CODEX.root / "agents", isolated.codex / "agents")
        prompt = "\n".join(strings(json.loads(isolated.run("codex", "debug", "prompt-input", "Start."))))
        listed = set(re.findall(r"^- (orch:[\w-]+):", prompt, re.MULTILINE))
        errors = [f"skill list of Codex and the package differ in {name}"
                  for name in sorted(listed ^ {f"orch:{name}" for name in CODEX.skills})]
        provider = f'{{name="stub",base_url="{url}/v1",wire_api="responses"}}'
        # Codex skips the hooks of a plugin the user has not trusted.
        isolated.run("codex", "exec", "--dangerously-bypass-hook-trust", "-c", 'model_provider="stub"',
                     "-c", f"model_providers.stub={provider}", "Start.")
        return errors + start_errors(CODEX, requests, isolated.repository)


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

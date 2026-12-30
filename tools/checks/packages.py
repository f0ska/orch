"""Checks of the generated files: rebuild, names, and differences between the two packages."""
import difflib
import json
import re
import sys
from pathlib import Path

from .repository import AGENTS, CLAUDE, CODEX, PACKAGES, REPO, CheckFailure, run, split_frontmatter, temporary_directory
from .texts import name_errors, script_errors

GENERATED = ("plugins", ".claude-plugin", ".agents")
# The harness-config skill names where the user's own agents live, and the prefix they must not take.
USER_AGENT_TEXTS = ("`~/.claude/agents/<name>.md`", "`~/.codex/agents/<name>.toml`", "`orch-`")

# Settings each harness keeps for its own agent format.
AGENT_SETTINGS = {
    "claude": {"model", "effort", "color"},
    "codex": {"model", "model_reasoning_effort", "nickname_candidates"},
}

# Passages that only the Codex package holds: a whole section, or whole lines.
CODEX_SECTIONS = {"skills/agent-boundaries/SKILL.md": "## Sandbox"}
CODEX_LINES = {
    "skills/agent-boundaries/SKILL.md": (
        "- Launch every subagent with parent-conversation inheritance disabled.",
    ),
    "skills/orchestration/contracts/root-authority.md": (
        "- Every `orch-reviewer` invocation includes the literal line `Use orch-explorer sub-agents for discovery.`",
    ),
}
# Lines that only the Claude package holds in the body of an agent.
BACKGROUND_LINES = (
    "- Long command and other assigned work that does not depend on its result -> "
    "launch the command with `run_in_background: true` and do that work while it runs.",
    "- Command running in the background and no other assigned work left -> "
    "end your turn without a tool call; the completion notification resumes you.",
)
CLAUDE_AGENT_LINES = {
    "reviewer": ("- Launch every Explorer without the `run_in_background` parameter.",),
    "verifier": BACKGROUND_LINES,
    "worker": BACKGROUND_LINES,
}

# Each harness names the plugin's icon in its own manifest fields.
ICON = "./assets/icon.svg"
ICON_FIELDS = {
    "claude": {"icon": ICON},
    "codex": {"interface": {"displayName": "orch", "logo": ICON, "composerIcon": ICON}},
}


def generated_files(root):
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for directory in GENERATED for path in (root / directory).rglob("*") if path.is_file()}


def build(output, *options, sources=REPO):
    run([sys.executable, str(sources / "tools/build.py"), *options, str(output)], output.parent, sources)
    return generated_files(output)


def check_rebuild():
    with temporary_directory() as directory:
        built = build(Path(directory, "build"))
    present = generated_files(REPO)
    tracked = set(run(["git", "ls-files", "-z", "--", *GENERATED], REPO, REPO).split("\0")) - {""}
    errors = [f"{path}: differs from a rebuild" for path in sorted(built.keys() | present.keys())
              if built.get(path) != present.get(path)]
    return errors + [f"{path}: tracked, but only branch release holds generated files" for path in sorted(tracked)]


def check_version():
    with temporary_directory() as directory:
        plain = build(Path(directory, "plain"))
        versioned = build(Path(directory, "versioned"), "--version", "1.2.3")
    for package in PACKAGES:
        path = f"plugins/{package.harness}/orch/.{package.harness}-plugin/plugin.json"
        expected = {**json.loads(plain.pop(path)), "version": "1.2.3"}
        if "version" in json.loads(generated_files(REPO)[path]) or json.loads(versioned.pop(path)) != expected:
            return [f"{path}: the version is not the only difference"]
    return [] if plain == versioned else ["a build with a version differs outside plugin.json"]


def check_texts():
    errors = []
    for package in PACKAGES:
        for path, text in package.files().items():
            where = f"{package.harness}/{path}"
            if path == "skills/harness-config/SKILL.md":
                for user_agent_text in USER_AGENT_TEXTS:
                    text = text.replace(user_agent_text, "")
            found = name_errors(text, package)
            if path.startswith(("skills/", "agents/")):
                found += script_errors(text, package)
            if path.endswith("/SKILL.md"):
                name = split_frontmatter(text)[0].get("name")
                if name != Path(path).parent.name:
                    found.append(f"skill name {name!r} differs from its directory")
            errors += [f"{where}: {error}" for error in found]
    return errors


def agent_errors(name):
    errors = []
    claude, claude_body = CLAUDE.agent(name)
    codex, codex_body = CODEX.agent(name)
    if (claude.pop("name", None), codex.pop("name", None)) != (name, f"orch-{name}"):
        errors.append("wrong registered name")
    descriptions = claude.pop("description", ""), codex.pop("description", "")
    if not all(descriptions) or not claude_body.strip() or not codex_body.strip():
        errors.append("empty description or body")
    claude_body = without_lines(claude_body, CLAUDE_AGENT_LINES.get(name, ()), f"agent {name}: the Claude package")
    errors += differences(claude_body, codex_body)
    errors += differences(*descriptions)
    for harness, settings in (("claude", claude), ("codex", codex)):
        if settings.keys() != AGENT_SETTINGS[harness]:
            errors.append(f"unexpected {harness} settings {sorted(settings)}")
    return errors


def differences(claude_text, codex_text):
    """Lines that still differ once agent names have one form; blank lines do not count."""
    def lines(text, package):
        for name in AGENTS:
            text = re.sub(rf"\b{package.agent_prefix}{name}\b", name, text)
        return [line for line in text.splitlines() if line.strip()]

    diff = "\n".join(difflib.unified_diff(
        lines(claude_text, CLAUDE), lines(codex_text, CODEX), "claude", "codex", n=0, lineterm=""))
    return [diff] if diff else []


def without_codex_passages(path, text):
    heading = CODEX_SECTIONS.get(path)
    if heading:
        text, count = re.subn(rf"^{re.escape(heading)}\n.*?(?=^## |\Z)", "", text, flags=re.DOTALL | re.MULTILINE)
        if count != 1:
            raise CheckFailure(f"{path}: {count} sections {heading!r} in the Codex package")
    return without_lines(text, CODEX_LINES.get(path, ()), f"{path}: the Codex package")


def without_lines(text, lines, where):
    for line in lines:
        if text.splitlines().count(line) != 1:
            raise CheckFailure(f"{where} must hold one line {line!r}")
        text = text.replace(f"{line}\n", "")
    return text


def without_icon(manifest, harness):
    data = json.loads(manifest)
    for key, value in ICON_FIELDS[harness].items():
        if data.pop(key, None) != value:
            raise CheckFailure(f"{harness} plugin.json: {key} must be {value}")
    return data


def check_differences():
    errors = [f"agent {name}: {error}" for name in AGENTS for error in agent_errors(name)]
    claude = {path: text for path, text in CLAUDE.files().items() if not path.startswith("agents/")}
    codex = {path: text for path, text in CODEX.files().items() if not path.startswith("agents/")}
    codex[".claude-plugin/plugin.json"] = codex.pop(".codex-plugin/plugin.json", "")
    for path in sorted(claude.keys() ^ codex.keys()):
        errors.append(f"{path}: only in the {'Claude' if path in claude else 'Codex'} package")
    if ICON.removeprefix("./") not in claude.keys() & codex.keys():
        errors.append(f"{ICON}: missing from a package")
    for path in sorted(claude.keys() & codex.keys()):
        if path == ".claude-plugin/plugin.json":
            same = without_icon(claude[path], "claude") == without_icon(codex[path], "codex")
            found = [] if same else ["differs in more than the icon fields"]
        elif path == "hooks/hooks.json":
            # Each hook script takes the harness name as its first argument.
            same = json.loads(claude[path]) == json.loads(codex[path].replace('.sh\\" codex ', '.sh\\" claude '))
            found = [] if same else ["differs in more than the harness argument"]
        elif path.startswith("skills/"):
            found = differences(claude[path], without_codex_passages(path, codex[path]))
        else:
            found = [] if claude[path] == codex[path] else ["differs"]
        errors += [f"{path}: {error}" for error in found]
    return errors

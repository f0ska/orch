#!/usr/bin/env python3
"""Generates the plugin packages and marketplace manifests from src/.

Usage: build.py [--version X.Y.Z] [OUTPUT_ROOT]   (default: this repository)

Under OUTPUT_ROOT writes plugins/<harness>/<plugin>/ and both marketplace manifests,
and removes every other file under each package directory.
The version goes into both plugin manifests; without it they hold none.

Source text conventions:
  `<name>`              name of a packaged skill or agent -> the name the target harness registers
  contract `<name>`     orchestration file name, kept as written; the same for scenario `<name>`
  <!-- harness: X -->   lines up to <!-- /harness --> go only into the package of harness X
"""
import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
HARNESSES = ("claude", "codex")
LICENSE_FILES = ("LICENSE", "NOTICE.md")
AGENT_SEPARATOR = {"claude": ":", "codex": "-"}
ICON = "./assets/icon.svg"

SPAN_RE = re.compile(r"`([^`\n]+)`")
FILE_NAME_PREFIXES = ("contract ", "scenario ")
DELEGATION_LINE = "Use {} sub-agents for discovery."
BLOCK_OPEN_RE = re.compile(r"<!-- harness: (\S+) -->")
BLOCK_CLOSE = "<!-- /harness -->"
BLOCK_LIKE_RE = re.compile(r"<!--\s*/?\s*harness\b")


class BuildError(Exception):
    pass


def select_blocks(text, harness, where):
    kept, block = [], None
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        marker = line.strip()
        opened = BLOCK_OPEN_RE.fullmatch(marker)
        if opened:
            if block:
                raise BuildError(f"{where}:{number}: harness block inside a harness block")
            if opened[1] not in HARNESSES:
                raise BuildError(f"{where}:{number}: unknown harness {opened[1]!r}")
            block = opened[1]
        elif marker == BLOCK_CLOSE:
            if not block:
                raise BuildError(f"{where}:{number}: harness block closed but not opened")
            block = None
        elif BLOCK_LIKE_RE.search(line):
            raise BuildError(f"{where}:{number}: malformed harness block marker")
        elif block in (None, harness):
            kept.append(line)
    if block:
        raise BuildError(f"{where}: unclosed harness block")
    return "".join(kept)


class Package:
    def __init__(self, plugin, harness):
        self.plugin = plugin
        self.harness = harness
        self.root = Path("plugins", harness, plugin["name"])
        self.skills = plugin["skills"]["shared"] + plugin["skills"][harness]
        self.known_skills = {name for group in plugin["skills"].values() for name in group}

    def skill_name(self, name, where):
        if name not in self.skills:
            raise BuildError(f"{where}: skill {name!r} is not in the {self.harness} package")
        return f"{self.plugin['name']}:{name}"

    def agent_name(self, name):
        return f"{self.plugin['name']}{AGENT_SEPARATOR[self.harness]}{name}"

    def text(self, text, where):
        def qualify(match):
            name = match[1]
            if match.string[:match.start()].endswith(FILE_NAME_PREFIXES):
                return match[0]
            if name in self.plugin["agents"]:
                return f"`{self.agent_name(name)}`"
            if name in self.known_skills:
                return f"`{self.skill_name(name, where)}`"
            return match[0]

        text = SPAN_RE.sub(qualify, select_blocks(text, self.harness, where))
        return text.replace(DELEGATION_LINE.format("explorer"), DELEGATION_LINE.format(self.agent_name("explorer")))

    def source(self, path):
        return self.text(path.read_text(encoding="utf-8"), path.relative_to(REPO))

    def hooks(self):
        return self.source(SRC / "hooks" / "hooks.json").replace("@HARNESS@", self.harness)

    def agent(self, name, metadata):
        where = f"src/agents/agents.toml [{name}]"
        body = self.source(SRC / "agents" / f"{name}.md")
        description = quoted(self.text(metadata["description"], where))
        settings = metadata[self.harness]
        if self.harness == "claude":
            lines = ["---", f"name: {name}", f"description: {description}"]
            for key, value in settings.items():
                if key == "skills":
                    lines += ["skills:", *(f"  - {self.skill_name(skill, where)}" for skill in value)]
                else:
                    lines.append(f"{key}: {value}")
            return f"{name}.md", "\n".join([*lines, "---", "", body])
        registered = self.agent_name(name)
        lines = [f"name = {quoted(registered)}", f"description = {description}"]
        lines += [f"{key} = {quoted(value)}" for key, value in settings.items()]
        escaped = body.replace("\\", "\\\\").replace('"""', '""\\"')
        return f"{registered}.toml", "\n".join([*lines, f'developer_instructions = """\n{escaped}"""', ""])

    def plugin_manifest(self, version):
        data = {key: self.plugin[key] for key in ("name", "description", "repository")}
        if self.harness == "claude":
            data["icon"] = ICON
        else:
            data["interface"] = {"displayName": self.plugin["name"], "logo": ICON, "composerIcon": ICON}
        return manifest(data if version is None else {**data, "version": version})

    def files(self, agents, version):
        files = {Path(f".{self.harness}-plugin/plugin.json"): self.plugin_manifest(version)}
        for name in LICENSE_FILES:
            files[Path(name)] = (REPO / name).read_text(encoding="utf-8")
        for skill in self.skills:
            for path in source_files(SRC / "skills" / skill):
                files[path.relative_to(SRC)] = self.source(path)
        for directory in ("assets", "hooks", "scripts"):
            for path in source_files(SRC / directory):
                files[path.relative_to(SRC)] = self.source(path)
        files[Path("hooks/hooks.json")] = self.hooks()
        for name in self.plugin["agents"]:
            file_name, content = self.agent(name, agents[name])
            files[Path("agents", file_name)] = content
        return {self.root / path: content for path, content in files.items()}


def quoted(value):
    """A JSON string or list of strings, which is also valid YAML and TOML."""
    return json.dumps(value, ensure_ascii=False)


def manifest(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def source_files(directory):
    return sorted(path for path in directory.rglob("*") if path.is_file())


def marketplaces(plugin, packages):
    name, description = plugin["name"], plugin["description"]
    claude, codex = (f"./{packages[harness].root.as_posix()}" for harness in HARNESSES)
    return {
        Path(".claude-plugin/marketplace.json"): manifest({
            "name": name,
            "description": description,
            "owner": {"name": name},
            "plugins": [{"name": name, "description": description, "source": claude}],
        }),
        Path(".agents/plugins/marketplace.json"): manifest({
            "name": name,
            "plugins": [{
                "name": name,
                "source": {"source": "local", "path": codex},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }],
        }),
    }


def require_set(kind, found, listed):
    found, listed = set(found), set(listed)
    if found != listed:
        raise BuildError(f"{kind} differ from src/plugin.toml: "
                         f"not listed {sorted(found - listed)}, missing {sorted(listed - found)}")


def generate(version=None):
    plugin = tomllib.loads((SRC / "plugin.toml").read_text(encoding="utf-8"))
    agents = tomllib.loads((SRC / "agents" / "agents.toml").read_text(encoding="utf-8"))
    require_set("skill groups", plugin["skills"], ("shared", *HARNESSES))
    require_set("skills", (path.name for path in (SRC / "skills").iterdir()),
                (name for group in plugin["skills"].values() for name in group))
    require_set("agent bodies", (path.stem for path in (SRC / "agents").glob("*.md")), plugin["agents"])
    require_set("agents in agents.toml", agents, plugin["agents"])
    packages = {harness: Package(plugin, harness) for harness in HARNESSES}
    files = marketplaces(plugin, packages)
    for package in packages.values():
        files |= package.files(agents, version)
    return packages, files


def write(output, packages, files):
    for path, content in files.items():
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    for package in packages.values():
        # Reverse order visits the content of a directory before the directory itself.
        for path in sorted((output / package.root).rglob("*"), reverse=True):
            if path.is_dir() and not path.is_symlink():
                if not any(path.iterdir()):
                    path.rmdir()
            elif path.relative_to(output) not in files:
                path.unlink()


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version")
    parser.add_argument("output", metavar="OUTPUT_ROOT", nargs="?", type=Path, default=REPO)
    options = parser.parse_args(argv)
    output = options.output.resolve()
    try:
        packages, files = generate(options.version)
    except BuildError as error:
        print(f"build: {error}", file=sys.stderr)
        return 1
    write(output, packages, files)
    print(f"build: {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

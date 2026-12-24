"""Dependency graph of the sources: core -> scenarios -> contracts -> glossary; core may also reference contracts.

Reference syntax recognised in skills/orchestration/**/*.md:
  contract `<name>`, contracts/<name>.md    -> contract
  scenario `<name>`, scenarios/<name>.md    -> scenario
  glossary.md, glossary "<term>"            -> glossary
  `orchestration`, skills/orchestration/SKILL.md, ](SKILL.md) -> core
  orchestration-<name>                      -> deleted legacy skill (always an error)
A scenario reference after "->" on a line of a scenario's
"## When the scenario ends" section is an exit, not a dependency.
Only the ALLOWED directions are accepted, so the graph is layered and acyclic;
a file referencing itself is an error too.
Agents and other skills' SKILL.md must not reference the orchestration skill at all;
the glossary must not reference any skill.
"""
import re

from .repository import SRC

PATTERNS = (
    ("contract", re.compile(r"\bcontract `([a-z0-9-]+)`|\bcontracts/([a-z0-9-]+)\.md")),
    ("scenario", re.compile(r"\bscenario `([a-z0-9-]+)`|\bscenarios/([a-z0-9-]+)\.md")),
    ("glossary", re.compile(r"\bglossary(?:\.md| \")()()")),
    ("legacy", re.compile(r"\borchestration-([a-z][a-z0-9-]*)()")),
    ("core", re.compile(r"`orchestration`()()|skills/orchestration/SKILL\.md()()|\]\((?:\.\./)?SKILL\.md\)()()")),
)
UPWARD_RE = re.compile(r"skills/orchestration/|\b(?:contracts|scenarios)/[a-z0-9-]+\.md|`orchestration`|\borchestration-[a-z]")
SKILL_REF_RE = re.compile(r"\bskill `[a-z0-9-]+`")

# (source kind, target kind) allowed as a dependency
ALLOWED = {
    ("core", "scenario"), ("core", "contract"), ("core", "glossary"),
    ("scenario", "contract"), ("scenario", "glossary"),
    ("contract", "glossary"),
}
# (source kind, target kind) allowed as an exit after "->"
EXITS = {("scenario", "scenario")}
EXIT_SECTION = "## When the scenario ends"


def kind_of(node):
    return node.split(":", 1)[0]


def collect_nodes():
    skill = SRC / "skills" / "orchestration"
    nodes = {"core": skill / "SKILL.md", "glossary": skill / "glossary.md"}
    for directory, kind in (("scenarios", "scenario"), ("contracts", "contract")):
        for path in sorted((skill / directory).glob("*.md")):
            nodes[f"{kind}:{path.stem}"] = path
    return nodes


def references(line):
    for kind, pattern in PATTERNS:
        for match in pattern.finditer(line):
            name = match.group(1) or match.group(2)
            yield (f"{kind}:{name}" if name else kind), match.start()


def numbered_lines(path):
    return enumerate(path.read_text(encoding="utf-8").splitlines(), 1)


def node_errors(node, path, nodes):
    section = ""
    for number, line in numbered_lines(path):
        if line.startswith("## "):
            section = line.strip()
        arrow = line.find("->") if section == EXIT_SECTION else -1
        where = f"{path.relative_to(SRC)}:{number}: {node}"
        if node == "glossary" and SKILL_REF_RE.search(line):
            yield f"{where} -> skill: forbidden direction"
        for target, position in references(line):
            pair = (kind_of(node), kind_of(target))
            if target == node:
                yield f"{where} -> {target}: self-reference"
            elif pair not in ALLOWED and not (pair in EXITS and 0 <= arrow < position):
                yield f"{where} -> {target}: forbidden direction"
            elif target not in nodes:
                yield f"{where} -> {target}: missing file"


def check():
    nodes = collect_nodes()
    errors = [error for node, path in nodes.items() for error in node_errors(node, path, nodes)]
    lower = [*sorted((SRC / "agents").iterdir()),
             *(path for path in sorted((SRC / "skills").glob("*/SKILL.md")) if path != nodes["core"])]
    errors += [f"{path.relative_to(SRC)}:{number}: lower layer -> orchestration: forbidden direction"
               for path in lower for number, line in numbered_lines(path) if UPWARD_RE.search(line)]
    return errors

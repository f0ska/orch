"""Rules for the names and script paths that a packaged text or an emitted hook context holds."""
import re

from .repository import AGENTS, PLUGIN

NOT_PACKAGED = ("git-cleanup", "orca", "symgraph", "workday-report", "harness-audit", "synced", "external-research")
ALL_SKILLS = {name for group in PLUGIN["skills"].values() for name in group}

SHORT_NAME_RE = re.compile(rf"(?<!contract )(?<!scenario )`({'|'.join(sorted(ALL_SKILLS | set(AGENTS)))})`")
PREFIXED_NAME_RE = re.compile(r"\borch[:-][a-z][a-z0-9-]*")
NOT_PACKAGED_RE = re.compile(rf"`({'|'.join(NOT_PACKAGED)})`")
FORBIDDEN = {
    "short agent name in the delegation line": re.compile(r"Use explorer sub-agents"),
    "personal- name": re.compile(r"personal-"),
    "path of a live harness configuration": re.compile(r"/\.(?:claude|codex)(?![\w-])"),
    "harness block marker": re.compile(r"<!--\s*/?\s*harness\b"),
}
PLUGIN_PATH_RE = re.compile(r"<plugin root>/([\w./-]*[\w-])")
SCRIPT_RE = re.compile(r"(?<!\w)(?:<plugin root>/)?[\w./-]*\w\.(?:py|sh)\b")


def name_errors(text, package):
    names = {f"orch:{name}" for name in package.skills} | {package.agent_prefix + name for name in AGENTS}
    errors = [f"short name {match[0]}" for match in SHORT_NAME_RE.finditer(text)]
    errors += [f"{match[0]} is in no {package.harness} package"
               for match in PREFIXED_NAME_RE.finditer(text) if match[0] not in names]
    errors += [f"skill outside the plugin {match[0]}" for match in NOT_PACKAGED_RE.finditer(text)]
    errors += [f"{kind}: {match[0]}" for kind, pattern in FORBIDDEN.items() for match in pattern.finditer(text)]
    if package.harness == "codex" and "long-commands" in text:
        errors.append("long-commands in the Codex package")
    return errors


def script_errors(text, package):
    errors = [f"<plugin root>/{match[1]} does not exist"
              for match in PLUGIN_PATH_RE.finditer(text) if not (package.root / match[1]).exists()]
    errors += [f"script named without the plugin root: {match[0]}"
               for match in SCRIPT_RE.finditer(text) if not match[0].startswith("<plugin root>/scripts/")]
    if "CLAUDE_PLUGIN_ROOT" in text:
        errors.append("CLAUDE_PLUGIN_ROOT, which a harness substitutes only in some texts")
    return errors

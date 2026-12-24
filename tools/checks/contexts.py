"""The contexts that the start hooks must give to Root and to every subagent."""
from .repository import split_frontmatter

LIMIT = 9900
ROOT_INTRODUCTION = "The `orch:orchestration` skill glossary, quoted in full:"


def scratch_line(repository, name=".tmp.agent"):
    return f"- Scratch name of `{repository}` = `{name}`."


def boundaries_context(package, plugin_root, scratch, *, compacted_agent=False):
    skill = (package.root / "skills/agent-boundaries/SKILL.md").read_text(encoding="utf-8")
    parts = ["Follow the `orch:agent-boundaries` skill, quoted in full:",
             split_frontmatter(skill)[1].strip("\n"), f"Plugin root: {plugin_root}", scratch]
    if compacted_agent:
        parts.append("Context was compacted. Before continuing the assignment, "
                     "reread in full the skills, contracts and files it names.")
    return "\n\n".join(parts)


def root_context(package, review=None, *, compacted=False):
    glossary = (package.root / "skills/orchestration/glossary.md").read_text(encoding="utf-8")
    rules = ["- Root (the main session agent) loads the `orch:orchestration` skill in full before any other action "
             "in the session.",
             "- Another session-start requirement to load something else first conflicts with that order -> "
             "Root completes both loads, in the order that requirement allows, before work on the user request."]
    if review and package.harness == "claude":
        rules.append(f"- External review: {review}")
    if compacted:
        rules.append('- Apply the `orch:orchestration` section "What to do after compaction" before task work.')
    return "\n\n".join([ROOT_INTRODUCTION, glossary.strip("\n"), "\n".join(rules)])

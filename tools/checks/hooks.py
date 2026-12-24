"""Runs the hook commands of each package with fixture payloads and configurations."""
import difflib
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .contexts import LIMIT, boundaries_context, root_context, scratch_line
from .repository import PACKAGES, CheckFailure, git_repository, run, temporary_directory
from .texts import name_errors, script_errors

SUPPORTED_PATH_BYTES = 300
DIAGNOSTIC_BYTES = 500


class Configuration:
    """A temporary HOME with a harness config, and the lines the hooks must derive from it; reviews: harness -> text."""

    def __init__(self, home, repository, config=None, scratch=".tmp.agent", reviews=None):
        self.home = home
        self.scratch = scratch_line(repository, scratch)
        self.reviews = reviews or {}
        home.mkdir()
        if config:
            write_config(home, config)


def write_config(home, config):
    path = home / ".config/orch/config.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(config, encoding="utf-8")


def diagnostic(home):
    """What harness-config.py check says about an invalid config."""
    script = PACKAGES[0].root / "scripts/harness-config.py"
    # check exits 2 for an invalid config; the shell turns exactly that into success.
    return run(["bash", "-c", '"$0" "$1" check 2>&1; [ $? = 2 ]', sys.executable, str(script)], home, home).rstrip("\n")


def invalid_configuration(home, repository, setting):
    """A config whose value is far over the context limit; returns the configuration and its cut diagnostic."""
    configuration = Configuration(home, repository)
    for padding in ("", "x"):  # one of them puts the cut inside a three-byte character
        value = padding + "€" * LIMIT
        write_config(home, setting.format(value))
        whole = diagnostic(home)
        if value not in whole:
            raise CheckFailure(f"harness-config.py check cuts its diagnostic: {whole[:200]}")
        cut = whole.encode()[:DIAGNOSTIC_BYTES].decode(errors="ignore")
        if len(cut.encode()) < DIAGNOSTIC_BYTES:
            break
    return configuration, cut


def configurations(directory, repository):
    harnesses = [package.harness for package in PACKAGES]
    review = '[{}.external_review]\nagent = "{}-reviewer"\ndesign = "replace"\nfinal = "add"\n'
    invalid_scratch, scratch_error = invalid_configuration(
        directory / "invalid-scratch", repository, '[scratch]\ndir = "{}"\n')
    invalid_scratch.scratch = (f"- Harness config is invalid: {scratch_error}\n"
                               "- Harness config is invalid -> Root reports it to the user and creates no harness scratch.")
    invalid_reviews = []
    for harness in harnesses:
        invalid_review, review_error = invalid_configuration(
            directory / f"invalid-{harness}-review", repository,
            f'[{harness}.external_review]\nagent = "{{}}"\ndesign = "add"\n')
        invalid_review.reviews[harness] = f"none; Root reports the invalid harness config to the user: {review_error}"
        invalid_reviews.append(invalid_review)
    return [
        Configuration(directory / "default", repository),
        Configuration(directory / "scratch-name", repository, '[scratch]\ndir = ".tmp.custom"\n', scratch=".tmp.custom"),
        Configuration(directory / "external-review", repository, "".join(review.format(name, name) for name in harnesses),
                      reviews={name: f"agent={name}-reviewer design=replace final=add." for name in harnesses}),
        invalid_scratch,
        *invalid_reviews,
    ]


def cases(package, plugin_root, configuration):
    """Name, event, payload fields and expected contexts of each start."""
    agent = package.agent_prefix + "worker"
    boundaries = boundaries_context(package, plugin_root, configuration.scratch)
    reread = boundaries_context(package, plugin_root, configuration.scratch, compacted_agent=True)
    return [
        ("startup", "SessionStart", {"source": "startup"},
         [boundaries, root_context(package, configuration.reviews.get(package.harness))]),
        ("compact", "SessionStart", {"source": "compact"},
         [boundaries, root_context(package, configuration.reviews.get(package.harness), compacted=True)]),
        ("compact of a packaged agent", "SessionStart",
         {"source": "compact", "agent_id": "a1", "agent_type": agent}, [reread]),
        ("compact of an agent without a type", "SessionStart", {"source": "compact", "agent_id": "a1"}, [reread]),
        ("compact of another agent", "SessionStart",
         {"source": "compact", "agent_id": "a1", "agent_type": "some-reviewer"}, [reread]),
        ("start of a packaged agent", "SubagentStart", {"agent_id": "a1", "agent_type": agent}, [boundaries]),
        ("start of another agent", "SubagentStart", {"agent_id": "a1", "agent_type": "some-reviewer"}, [boundaries]),
    ]


def outputs(event, fields, plugin_root, home, cwd, *, background=False, environment=None):
    """The parsed outputs of the synchronous handlers of an event, or of its background ones; without the empty ones."""
    payload = {"session_id": "s1", "hook_event_name": event, "cwd": str(cwd), **fields}
    matched = fields["source"] if event == "SessionStart" else fields["agent_type"]
    handlers = json.loads((plugin_root / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]
    found = []
    for group in handlers[event]:
        if not re.fullmatch(group.get("matcher", ".*"), matched):
            continue
        for handler in group["hooks"]:
            if handler.get("async", False) == background:
                found.append(run(["bash", "-c", handler["command"]], home, home, stdin=json.dumps(payload), environment={
                    "CLAUDE_PLUGIN_ROOT": str(plugin_root), "CLAUDE_PLUGIN_DATA": str(home / "plugin-data"),
                    **(environment or {})}))
    return [json.loads(output) for output in found if output]


def emitted(event, fields, plugin_root, configuration, repository):
    contexts = []
    for output in outputs(event, fields, plugin_root, configuration.home, repository):
        if output.keys() == {"systemMessage"}:
            continue
        specific = output["hookSpecificOutput"]
        if specific["hookEventName"] != event:
            raise CheckFailure(f"hookEventName {specific['hookEventName']!r} for {event}")
        contexts.append(specific["additionalContext"])
    return contexts


def context_errors(contexts, expected, package, paths):
    if len(contexts) != len(expected):
        return [f"{len(contexts)} contexts instead of {len(expected)}"]
    errors = []
    for actual, wanted in zip(contexts, expected):
        if actual != wanted:
            errors.append("\n".join(difflib.unified_diff(
                wanted.splitlines(), actual.splitlines(), "expected", "emitted", n=0, lineterm="")))
        if (size := len(actual.encode())) > LIMIT:
            errors.append(f"context of {size} bytes, limit {LIMIT}")
        for path in paths:
            actual = actual.replace(str(path), "")
        errors += name_errors(actual, package) + script_errors(actual, package)
    return errors


def path_of_supported_length(parent, letter):
    missing = SUPPORTED_PATH_BYTES - len(str(parent).encode()) - 2
    if missing < 2:
        raise CheckFailure(f"temporary directory path is too long: {parent}")
    return parent / (letter * (missing // 2)) / (letter * (missing - missing // 2))


def check():
    errors = []
    with temporary_directory() as directory, ThreadPoolExecutor() as pool:
        directory = Path(directory).resolve()
        repository = git_repository(path_of_supported_length(directory, "r"))
        homes = configurations(directory, repository)
        runs = []
        for package, letter in zip(PACKAGES, "pq"):
            plugin_root = path_of_supported_length(directory, letter)
            shutil.copytree(package.root, plugin_root)
            for configuration in homes:
                for name, event, fields, expected in cases(package, plugin_root, configuration):
                    runs.append((f"{package.harness}, {configuration.home.name} config, {name}", expected, package,
                                 (plugin_root, repository, configuration.home),
                                 pool.submit(emitted, event, fields, plugin_root, configuration, repository)))
        for where, expected, package, paths, future in runs:
            try:
                found = context_errors(future.result(), expected, package, paths)
            except CheckFailure as failure:
                found = [str(failure)]
            errors += [f"{where}: {error}" for error in found]
    return errors

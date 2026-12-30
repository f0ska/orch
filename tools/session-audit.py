#!/usr/bin/env python3
"""Finds places worth reading in recorded Claude Code sessions, before an audit of the harness.

session-audit.py list --since DATE [--until DATE] [--project TEXT]   one line per session active in the period
session-audit.py candidates SESSION [--since DATE] [--until DATE]    the session's candidates, delegated agents included
session-audit.py show FILE FIRST LAST                                the records of FILE between two line numbers

DATE is YYYY-MM-DD or YYYY-MM-DDTHH:MM in UTC, --until is exclusive; SESSION is a session id or its beginning.
Reads transcripts under $CLAUDE_CONFIG_DIR/projects (default ~/.claude) and writes nothing.
In `list`, "asked" counts requested external reviews by kind and "external" the results; compare the stop-loss lines with the reviews.
A candidate is a pattern match, not a finding: read its context with `show` before drawing a conclusion.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

PROJECTS = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
MAX_PER_KIND = 40

SECRET = re.compile(r"""(?i)((?:pass(?:word|wd)?|secret|token|api[_-]?key|authorization|bearer|cookie)\w*(?:\\*["'])?\s*[:= ]\s*(?:\\*["'])?)(?:bearer\s+)?[^\s"',;\\]{4,}""")
NOT_TYPED = ("<", "[SYSTEM", "[handback", "[Request interrupted", "Another Claude session", "This session is being continued",
             "Base directory for this skill", "The coordinator sent", "Caveat:")
DENIED = re.compile(r"hook error|hook (?:denied|blocked)|permission (?:to use|for this action).{0,60}denied|has been denied|was denied by", re.I)
WAIT_LOOP = re.compile(r"\b(?:until|while|for)\b.{0,200}?\bsleep\s+\d", re.S)
DETACHED = re.compile(r"\b(?:nohup|setsid)\b|\)\s*(?:</dev/null\s*)?(?:>\s*\S+\s*)?(?:2>&1\s*)?&\s*(?:\n|$)")
# The recorded sessions are in English and Ukrainian.
ADMITS = re.compile(r"\b(?:I (?:missed|forgot|overlooked|should have|wrongly|mistakenly)|my mistake|by mistake|was premature|prematurely)\b"
                    r"|помиливс|помилков|пропустив|недогля|забув|передчасн|мав (?:би )?спершу", re.I)
REVIEW_MODE = re.compile(r"\bmode=(design|final|spec)(?![\w-])")
# The status line of the external review agent, also when the agent rewords the text around it, and its format before 2026-12-25.
EXTERNAL_RESULT = re.compile(r"external-review(?:: *(\w+)| lane=\S+ (exit=\d+))")
BACKGROUND = re.compile(r"(?:running in background with ID: |moved to the background \(ID: )(\w+)")
FINISHED = re.compile(r"<task-id>(\w+)</task-id>|Successfully stopped task: (\w+)")
STOP_LOSS = re.compile(r"\|\s*part:[^|\n]+\|\s*earlier corrections:[^|\n]+\|\s*`?(continue|stop-loss)\b")
COMMIT = re.compile(r"\bgit\b[^|;&\n]*\bcommit\b(?!-)")


def clean(text, limit=300):
    return SECRET.sub(r"\1<redacted>", re.sub(r"\s+", " ", text or "")).strip()[:limit]


def joined(content):
    if isinstance(content, str):
        return content
    return " ".join(part.get("text", "") for part in content or [] if isinstance(part, dict))


def records(path):
    """Yields (line, time, kind, tool, text, raw): raw is the input of a call, otherwise the whole record."""
    with open(path, encoding="utf-8", errors="replace") as lines:
        for number, line in enumerate(lines, 1):
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if not isinstance(record, dict):
                continue
            at = (record.get("timestamp") or "")[:19]
            if record.get("type") == "attachment":
                attachment = record.get("attachment") or {}
                if attachment.get("type") == "queued_command":
                    yield number, at, "user", "", joined(attachment.get("prompt")), record
                continue
            if record.get("type") not in ("user", "assistant"):
                continue
            content = (record.get("message") or {}).get("content")
            for block in [{"type": "text", "text": content}] if isinstance(content, str) else content or []:
                kind = block.get("type")
                if kind == "text":
                    yield number, at, "agent" if record["type"] == "assistant" else "user", "", block.get("text", ""), record
                elif kind == "tool_use":
                    call = block.get("input") or {}
                    yield number, at, "call", block.get("name", ""), json.dumps(call, ensure_ascii=False), call
                elif kind == "tool_result":
                    yield number, at, "error" if block.get("is_error") else "result", "", joined(block.get("content")), record


def is_typed(kind, text, raw):
    return (kind == "user" and not raw.get("isMeta") and not raw.get("isCompactSummary")
            and bool(text.strip()) and not text.lstrip().startswith(NOT_TYPED))


def examine(path, since, until, main):
    """The candidates of one transcript in the period, by kind, and its counters."""
    found, counts = collections.defaultdict(list), collections.Counter()
    background, last_agent, waiting = {}, "", None

    def add(kind, number, at, text):
        found[kind].append((number, at, text))

    for number, at, kind, tool, text, raw in records(path):
        # Tracked from the start of the file: a command launched before the period can still run in it.
        # The notice follows the output the command had printed so far.
        if kind in ("result", "error"):
            background.update((task, number) for task in BACKGROUND.findall(text[-1200:]))
        if kind in ("result", "user"):
            for task in FINISHED.finditer(text):
                background.pop(task[1] or task[2], None)
        if not since <= at < until:
            if kind == "agent" and text.strip():
                last_agent = text
            continue
        counts["records"] += 1
        if kind in ("error", "result") and DENIED.search(text[:400]):
            add("tool call denied", number, at, clean(text, 220))
        if kind == "user" and "[handback-send-enforce]" in text:
            add("harness demanded the report", number, at, "after: " + clean(last_agent, 200))
        if tool == "SubagentHandback":
            report = str(raw.get("message", ""))
            result = EXTERNAL_RESULT.search(report[:300])
            if result:
                counts["external " + (result[1] or result[2])] += 1
            if background:
                add("report delivered while its own background command was still running", number, at,
                    f"launched at line {sorted(background.values())}; report: {clean(report, 200)}")
            elif re.search(r"BLOCKED|STOPPED", report[:600]):
                add("report says BLOCKED or STOPPED", number, at, clean(report, 260))
        if tool in ("Agent", "Task"):
            mode = REVIEW_MODE.search(str(raw.get("prompt", "")))
            if mode:
                counts["asked " + mode[1]] += 1
            elif str(raw.get("subagent_type", "")).endswith("reviewer"):
                counts["internal review"] += 1
        if tool == "Bash":
            command = str(raw.get("command", ""))
            if WAIT_LOOP.search(command):
                add("waited in a sleep loop", number, at, clean(command, 200))
            if DETACHED.search(command):
                add("detached its own command", number, at, clean(command[-240:], 200))
            if main and COMMIT.search(command):
                counts["commit"] += 1
        # Stated to the user in a direct edit, written to the ledger in a normal-product task.
        if main and kind in ("agent", "call"):
            for line in STOP_LOSS.finditer(text):
                counts["stop-loss line"] += 1
                if line[1] == "stop-loss":
                    add("stop-loss fired", number, at, clean(text[max(0, line.start() - 160):line.end() + 200], 360))
        if kind == "agent" and text.strip():
            if waiting:
                add("user exchange", *waiting[:2], waiting[2] + " || AGENT THEN: " + clean(text, 220))
                waiting = None
            hit = ADMITS.search(text)
            if hit:
                add("agent mentions a mistake", number, at, clean(text[max(0, hit.start() - 120):hit.end() + 160]))
            last_agent = text
        if main and is_typed(kind, text, raw):
            if waiting:
                add("user exchange", *waiting)
            asked = last_agent.strip().split("\n")[-1] or "(start)"
            waiting = (number, at, f"AGENT ASKED: {clean(asked[-220:], 220)} || USER: {clean(text, 220)}")
    if waiting:
        add("user exchange", *waiting)
    return dict(found), counts


def transcripts(main):
    return [main, *sorted(main.with_suffix("").glob("subagents/**/*.jsonl"))]


def role_of(path, main):
    if path == main:
        return "main agent"
    try:
        return json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8")).get("agentType", "delegated agent")
    except (OSError, ValueError):
        return "delegated agent"


def summary(job):
    main, since, until = job
    files = transcripts(main)
    # A file last written before the period holds nothing from it.
    earliest = datetime.datetime.fromisoformat(since).replace(tzinfo=datetime.timezone.utc).timestamp()
    counts, kinds, agents = collections.Counter(), collections.Counter(), 0
    for path in files:
        if path.stat().st_mtime < earliest:
            continue
        found, own = examine(path, since, until, path == main)
        counts += own
        kinds.update({kind: len(items) for kind, items in found.items()})
        agents += path != main and own["records"] > 0
    return main, agents, counts, kinds


def list_sessions(options):
    mains = [path for path in sorted(PROJECTS.glob("*/*.jsonl")) if options.project in path.parent.name]
    with ProcessPoolExecutor() as pool:
        rows = [row for row in pool.map(summary, [(path, options.since, options.until) for path in mains], chunksize=8) if row[2]["records"]]
    for main, agents, counts, kinds in rows:
        facts = [f"{name} {number}" for name, number in sorted(counts.items()) if name not in ("records", "stop-loss line")]
        facts.append(f"stop-loss line {counts['stop-loss line']}")
        print(f"{main.stem}  {main.parent.name}  {agents} agents")
        print("    " + ", ".join(facts))
        if kinds:
            print("    candidates: " + ", ".join(f"{kind} {number}" for kind, number in kinds.most_common()))
    print(f"{len(rows)} sessions")


def print_candidates(options):
    mains = list(PROJECTS.glob(f"*/{options.session}*.jsonl"))
    if len(mains) != 1:
        sys.exit(f"{len(mains)} sessions start with {options.session!r}")
    for path in transcripts(mains[0]):
        found, _ = examine(path, options.since, options.until, path == mains[0])
        if found:
            print(f"\n--- {role_of(path, mains[0])}: {path}")
        for kind, items in found.items():
            print(f"[{kind}] {len(items)}" + (f", first {MAX_PER_KIND} shown" if len(items) > MAX_PER_KIND else ""))
            for number, at, text in items[:MAX_PER_KIND]:
                print(f"  line {number} {at}: {text}")


def show(options):
    for number, at, kind, tool, text, _ in records(options.file):
        if number > options.last:
            break
        if number >= options.first:
            print(f"{number} {at} {kind} {tool} {clean(text, 600)}")


def moment(text):
    try:
        return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M" if "T" in text else "%Y-%m-%d").isoformat()
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    for name, action in (("list", list_sessions), ("candidates", print_candidates)):
        command = commands.add_parser(name)
        command.set_defaults(action=action)
        if action is list_sessions:
            command.add_argument("--project", default="", help="part of the project directory name")
        else:
            command.add_argument("session")
        command.add_argument("--since", type=moment, required=action is list_sessions, default="0001-01-01")
        command.add_argument("--until", type=moment, default="9999-12-31")
    command = commands.add_parser("show")
    command.set_defaults(action=show)
    command.add_argument("file")
    command.add_argument("first", type=int)
    command.add_argument("last", type=int)
    options = parser.parse_args()
    options.action(options)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())

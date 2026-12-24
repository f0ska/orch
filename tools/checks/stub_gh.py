#!/usr/bin/env python3
"""Stands in for gh: answers the two commands of publish-release.sh from the directory $STUB_GH and records each release."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

STATE = Path(os.environ["STUB_GH"])
RELEASES = STATE / "releases.json"


def branch_version():
    path = "release:plugins/claude/orch/.claude-plugin/plugin.json"
    shown = subprocess.run(["git", "--git-dir", os.environ["STUB_GH_ORIGIN"], "show", path],
                           capture_output=True, text=True, check=True)
    return json.loads(shown.stdout)["version"]


def main(argv):
    failing = os.environ.get("STUB_GH_FAIL")
    if argv == ["api", "--paginate", "repos/{owner}/{repo}/releases?per_page=100"]:
        if failing == "list":
            # A valid but incomplete answer: only the exit status tells.
            print("[]")
            print("stub: list refused", file=sys.stderr)
            return 1
        print(RELEASES.read_text(encoding="utf-8"))
        return 0
    command, create, tag, archive, *options, title, notes_option, notes = argv
    if [command, create, *options, title, notes_option] != [
            "release", "create", "--verify-tag", "--latest", "--title", tag, "--notes-file"]:
        print(f"stub: unexpected arguments {argv}", file=sys.stderr)
        return 1
    if branch_version() != tag.removeprefix("v"):
        print(f"stub: branch release does not hold {tag} yet", file=sys.stderr)
        return 1
    if failing == "create":
        print("stub: create refused", file=sys.stderr)
        return 1
    shutil.copy(archive, STATE / f"{tag}.tar.gz")
    shutil.copy(notes, STATE / f"{tag}.md")
    releases = json.loads(RELEASES.read_text(encoding="utf-8"))
    RELEASES.write_text(json.dumps([{"tag_name": tag, "draft": False}, *releases]), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

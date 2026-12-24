#!/usr/bin/env python3
"""Builds the packages, then checks the plugin sources, the packages, and both packages installed in isolated harness configurations.

Usage: check.py
Exit 0: every check passed. Exit 1: at least one failed.
Needs git, bash, jq, claude and codex on PATH; uses no credentials and no live harness configuration.
"""
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True

import build  # noqa: E402
from checks import agents, dependencies, hooks, installed, packages, release, updates  # noqa: E402
from checks.repository import CheckFailure  # noqa: E402

CHECKS = {
    "packages equal a second build and are untracked": packages.check_rebuild,
    "build with a version": packages.check_version,
    "names, paths and scripts in the packages": packages.check_texts,
    "differences between the packages": packages.check_differences,
    "dependency graph of the sources": dependencies.check,
    "start hooks with fixture payloads": hooks.check,
    "update notice and request with a loopback server": updates.check,
    "codex agents kept current by the start handler": agents.check,
    "claude validation": installed.check_claude_validation,
    "claude installation and real start": installed.check_claude,
    "codex installation and real start": installed.check_codex,
    "claude and codex installation with a version": installed.check_version,
    "install.sh: installation, update and removal": installed.check_installer,
    "publish-release.sh with a local origin and a stub gh": release.check,
}


def errors_of(check):
    try:
        return check()
    except CheckFailure as failure:
        return [str(failure)]
    except Exception:
        return [traceback.format_exc()]


def main():
    if len(sys.argv) > 1:
        print(__doc__, file=sys.stderr)
        return 2
    if build.main([]):
        return 1
    failed = 0
    with ThreadPoolExecutor(len(CHECKS)) as pool:
        for name, errors in zip(CHECKS, pool.map(errors_of, CHECKS.values())):
            print(f"{'FAIL' if errors else 'ok  '} {name}")
            for error in errors:
                print("     " + error.rstrip().replace("\n", "\n     "))
            failed += bool(errors)
    print(f"{len(CHECKS) - failed} of {len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Keeps the latest released version of the plugin and tells when it is newer than this package.

Usage:
  update-check.py request            asks the repository for its latest release, at most once a day; prints nothing
  update-check.py notice <harness>   prints the update message for the user, or why the harness config is invalid;
                                     nothing when there is nothing to tell
A package without a version makes no request and gives no update message.
State: update-check.json in $CLAUDE_PLUGIN_DATA; a missing or damaged one counts as empty.
"""
import fcntl
import http.client
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
RELEASE_RE = re.compile(rf"/releases/tag/v({VERSION_RE.pattern})$")
REQUEST_INTERVAL = 24 * 60 * 60
# The harness may not enforce its own limit on a background hook.
TIME_LIMIT = 10
UPDATE = {
    "claude": "Update: claude plugin update orch@orch, then restart the open sessions.",
    "codex": "Update: codex plugin marketplace upgrade orch, then start codex and trust the plugin's hooks.",
}


def numbers(version):
    match = VERSION_RE.fullmatch(version) if isinstance(version, str) else None
    return tuple(int(part) for part in match.groups()) if match else None


def manifest():
    path = next(path for harness in UPDATE if (path := PLUGIN_ROOT / f".{harness}-plugin/plugin.json").is_file())
    return json.loads(path.read_text(encoding="utf-8"))


def config_check():
    """Whether update checks are on, and the diagnostic of an invalid harness config."""
    result = subprocess.run([sys.executable, str(PLUGIN_ROOT / "scripts/harness-config.py"), "update-check"],
                            capture_output=True, text=True, encoding="utf-8")
    return result.stdout.strip() == "true", result.stderr.strip() if result.returncode else ""


class State:
    """latest: version of the last successful answer, absent before it; attempted: time of the last request."""

    def __init__(self, directory):
        self.path = directory / "update-check.json"

    def read(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            valid = (isinstance(data, dict) and type(data.get("attempted")) is int
                     and ("latest" not in data or numbers(data["latest"])))
        except (OSError, ValueError):
            return {}
        return data if valid else {}

    @contextmanager
    def locked(self):
        """One process at a time; the system releases the lock of a process that dies."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.with_suffix(".lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def write(self, data):
        """Only under the lock, which makes the name of the temporary file unique."""
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(data), encoding="utf-8")
        temporary.replace(self.path)

    def start_attempt(self):
        """Records an attempt and returns its time, or None when no request is due."""
        with self.locked():
            data, now = self.read(), int(time.time())
            # An attempt in the future comes from a clock that was wrong.
            if "attempted" in data and 0 <= now - data["attempted"] < REQUEST_INTERVAL:
                return None
            self.write({**data, "attempted": now})
            return now

    def finish_attempt(self, attempted, latest):
        with self.locked():
            # A later attempt owns the state.
            if self.read().get("attempted") == attempted:
                self.write({"attempted": attempted, "latest": latest})


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


def latest_release(repository):
    """The version that <repository>/releases/latest redirects to, or None."""
    # The default User-Agent would name the user's Python version.
    request = urllib.request.Request(f"{repository}/releases/latest", headers={"User-Agent": "orch"})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=TIME_LIMIT):
            return None
    except urllib.error.HTTPError as answer:
        with answer:
            location = answer.headers.get("Location", "") if 300 <= answer.code < 400 else ""
    except (OSError, ValueError, http.client.HTTPException):
        return None
    release = RELEASE_RE.search(location)
    return release[1] if release else None


def request(state):
    # Ends the process also while it resolves a host name, which no socket timeout covers.
    watchdog = threading.Timer(TIME_LIMIT, os._exit, (0,))
    watchdog.daemon = True
    watchdog.start()
    package = manifest()
    if not numbers(package.get("version")) or not config_check()[0]:
        return
    try:
        attempted = state.start_attempt()
        if attempted is not None and (latest := latest_release(package["repository"])):
            state.finish_attempt(attempted, latest)
    except OSError:
        pass  # Without a recorded attempt there is no request.


def notice(state, harness):
    enabled, diagnostic = config_check()
    if diagnostic:
        return f"orch: the harness config is invalid: {diagnostic}"
    installed, latest = manifest().get("version"), state.read().get("latest")
    if not enabled or not numbers(installed) or not latest or numbers(latest) <= numbers(installed):
        return ""
    return f"orch {latest} is available, {installed} is installed. {UPDATE[harness]}"


def main(argv):
    state = State(Path(os.environ["CLAUDE_PLUGIN_DATA"]))
    if argv == ["request"]:
        request(state)
    elif len(argv) == 2 and argv[0] == "notice" and argv[1] in UPDATE:
        if message := notice(state, argv[1]):
            print(message)
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

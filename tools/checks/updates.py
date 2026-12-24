"""Runs the start handlers of packages with a version against a loopback server in place of the repository."""
import fcntl
import json
import shutil
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .hooks import invalid_configuration, outputs, write_config
from .packages import build
from .repository import PACKAGES, CheckFailure, temporary_directory

INSTALLED = "0.9.0"
NEWER = "0.10.0"
STATE = "plugin-data/update-check.json"
DAY = 24 * 60 * 60
SIMULTANEOUS_STARTS = 8
GATHERING_SECONDS = 2  # for the simultaneous starts to reach the lock; a slower machine only weakens the check
UPDATE_COMMANDS = {"claude": "claude plugin update orch@orch", "codex": "codex plugin marketplace upgrade orch"}


class Repository:
    """Answers with a redirect to location, or with 404 without one, and records each request."""

    def __init__(self, url):
        self.url = url
        self.requests = []
        self.location = None

    def release(self, version):
        self.location = f"{self.url}/releases/tag/v{version}"


@contextmanager
def loopback_repository():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            repository.requests.append((self.path, dict(self.headers)))
            self.send_response(302 if repository.location else 404)
            if repository.location:
                self.send_header("Location", repository.location)
            self.end_headers()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    repository = Repository(f"http://127.0.0.1:{server.server_port}/owner/name")
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        yield repository
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


class Start:
    """Session starts of one package with one HOME."""

    def __init__(self, package, plugin_root, home):
        self.package = package
        self.plugin_root = plugin_root
        self.home = home
        home.mkdir(exist_ok=True)
        if package.harness == "codex":  # current agents, so that the messages are only about the update check
            shutil.copytree(plugin_root / "agents", home / ".codex/agents", dirs_exist_ok=True)

    def outputs(self, background, source, fields):
        return outputs("SessionStart", {"source": source, **fields}, self.plugin_root, self.home, self.home,
                       background=background)

    def request(self, source="startup", **fields):
        if found := self.outputs(True, source, fields):
            raise CheckFailure(f"the background handler prints {found}")

    def messages(self, source="startup", **fields):
        return [output["systemMessage"] for output in self.outputs(False, source, fields) if "systemMessage" in output]

    def change_manifest(self, **changes):
        path = self.plugin_root / f".{self.package.harness}-plugin/plugin.json"
        data = {**json.loads(path.read_text(encoding="utf-8")), **changes}
        path.write_text(json.dumps({key: value for key, value in data.items() if value is not None}), encoding="utf-8")

    def age_attempt(self, seconds):
        path = self.home / STATE
        state = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps({**state, "attempted": int(time.time()) - seconds}), encoding="utf-8")


def package_errors(package, plugin_root, directory):
    errors = []

    def expect(name, actual, expected):
        if actual != expected:
            errors.append(f"{package.harness}, {name}: {actual!r} instead of {expected!r}")

    def start(name):
        return Start(package, plugin_root, directory / name)

    def notified(name, messages, latest=NEWER):
        parts = (latest, INSTALLED, UPDATE_COMMANDS[package.harness])
        if len(messages) != 1 or not all(part in messages[0] for part in parts):
            errors.append(f"{package.harness}, {name}: no notice with {parts} in {messages}")

    with loopback_repository() as repository:
        requests = repository.requests
        start("any").change_manifest(repository=repository.url)

        for latest, newer in ((NEWER, True), (INSTALLED, False), ("0.8.10", False)):
            repository.release(latest)
            known = start(f"known-{latest}")
            expect(f"before {latest} is known", known.messages(), [])
            known.request()
            for source in ("startup", "resume", "clear", "fork"):
                if newer:
                    notified(f"{source} with {latest} known", known.messages(source))
                else:
                    expect(f"{source} with {latest} known", known.messages(source), [])
        expect("requests", [path for path, _ in requests], ["/owner/name/releases/latest"] * 3)
        host = repository.url.split("/")[2]
        for _, headers in requests:
            expect("headers", headers, {
                "Accept-Encoding": "identity", "Host": host, "User-Agent": "orch", "Connection": "close"})

        requests.clear()
        known = start(f"known-{NEWER}")
        expect("messages on compact", known.messages("compact"), [])
        expect("messages of a subagent", known.messages(agent_id="a1"), [])
        known.request()
        known.age_attempt(DAY - 60)
        known.request()
        expect("requests within a day", len(requests), 0)
        known.age_attempt(DAY)
        known.request("compact")
        known.request(agent_id="a1")
        expect("requests on compact and of a subagent", len(requests), 0)
        for location in (None, f"{repository.url}/releases", f"{repository.url}/releases/tag/v1.0.0-rc1"):
            requests.clear()
            repository.location = location
            known.age_attempt(DAY)
            known.request()
            known.request()
            expect(f"requests with the answer {location}", len(requests), 1)
            notified(f"after the answer {location}", known.messages())

        requests.clear()
        repository.release(NEWER)
        write_config(known.home, "[updates]\ncheck = false\n")
        known.age_attempt(DAY)
        known.request()
        expect("messages with the check off", known.messages(), [])
        configuration, diagnostic = invalid_configuration(directory / "invalid", directory, '[updates]\ncheck = "{}"\n')
        invalid = Start(package, plugin_root, configuration.home)
        (invalid.home / STATE).parent.mkdir()
        (invalid.home / STATE).write_text(json.dumps({"attempted": 0, "latest": NEWER}), encoding="utf-8")
        invalid.request()
        expect("messages with an invalid config", invalid.messages(), [f"orch: the harness config is invalid: {diagnostic}"])
        write_config(known.home, "[updates]\ncheck = true\n")
        known.change_manifest(version=None)
        known.request()
        expect("messages without a version", known.messages(), [])
        known.change_manifest(version=INSTALLED)
        expect("requests with the check off, an invalid config and no version", len(requests), 0)
        notified("check on again", known.messages())

        for damaged in ("{", "[]", '{"attempted": "now"}', '{"attempted": 1, "latest": "new"}'):
            requests.clear()
            (known.home / STATE).write_text(damaged, encoding="utf-8")
            expect(f"messages with the state {damaged}", known.messages(), [])
            known.request()
            expect(f"requests with the state {damaged}", len(requests), 1)
            notified(f"after the state {damaged}", known.messages())

        requests.clear()
        known.age_attempt(DAY)
        with ThreadPoolExecutor(SIMULTANEOUS_STARTS) as pool:
            with open((known.home / STATE).with_suffix(".lock"), "w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                starts = [pool.submit(known.request) for _ in range(SIMULTANEOUS_STARTS)]
                time.sleep(GATHERING_SECONDS)
                expect("requests while another process decides", len(requests), 0)
            for finished in starts:
                finished.result()
        expect("requests of simultaneous starts", len(requests), 1)

        requests.clear()
        unwritable = start("unwritable")
        (unwritable.home / "plugin-data").write_text("", encoding="utf-8")
        unwritable.request()
        expect("requests with an unwritable data directory", len(requests), 0)

        with socket.socket() as closed:  # bound but not listening, so every connection is refused
            closed.bind(("127.0.0.1", 0))
            known.change_manifest(repository=f"http://127.0.0.1:{closed.getsockname()[1]}/owner/name")
            known.age_attempt(DAY)
            known.request()
        known.change_manifest(repository=repository.url)
        known.request()
        expect("requests within a day after an unreachable server", len(requests), 0)
        notified("after an unreachable server", known.messages())
    return errors


def check():
    with temporary_directory() as directory, ThreadPoolExecutor() as pool:
        directory = Path(directory).resolve()
        build(directory / "orch", "--version", INSTALLED)
        runs = []
        for package in PACKAGES:
            homes = directory / package.harness
            homes.mkdir()
            runs.append(pool.submit(package_errors, package, directory / "orch/plugins" / package.harness / "orch", homes))
        return [error for future in runs for error in future.result()]

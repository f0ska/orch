"""Runs tools/publish-release.sh in a copy of the sources against a local bare origin and the stub gh."""
import json
import os
import re
import shutil
import tarfile
from pathlib import Path

from .packages import build, generated_files
from .repository import REPO, CheckFailure, git_repository, run, temporary_directory

IDENTITY = {f"GIT_{role}_{key}": value for role in ("AUTHOR", "COMMITTER")
            for key, value in (("NAME", "check"), ("EMAIL", "check@example.invalid"))}


class Publication:
    def __init__(self, directory):
        self.directory = directory
        self.origin = directory / "origin.git"
        self.sources = git_repository(directory / "sources")
        self.releases = directory / "releases"
        self.releases.mkdir()
        (self.releases / "releases.json").write_text('[{"tag_name": "v9.0.0", "draft": true}]', encoding="utf-8")
        (directory / "bin").mkdir()
        (directory / "bin/gh").symlink_to(REPO / "tools/checks/stub_gh.py")
        self.git("init", "-q", "--bare", str(self.origin))
        self.git("remote", "add", "origin", str(self.origin))
        self.git("checkout", "-q", "-b", "master")
        for name in ("src", "tools"):
            shutil.copytree(REPO / name, self.sources / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("LICENSE", "NOTICE.md"):
            shutil.copy2(REPO / name, self.sources)

    def run(self, *command, **environment):
        return run(command, self.directory, self.sources, environment={
            **IDENTITY, "PATH": f"{self.directory / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "STUB_GH": str(self.releases), "STUB_GH_ORIGIN": str(self.origin), **environment})

    def git(self, *arguments):
        return self.run("git", *arguments).strip()

    def commit(self, subject, branch="master"):
        """A commit that changes the packages, pushed to a branch of origin."""
        self.git("checkout", "-q", "-B", branch)
        with (self.sources / "src/skills/testing/SKILL.md").open("a", encoding="utf-8") as skill:
            skill.write(f"\n{subject}\n")
        self.git("add", "--all")
        self.git("commit", "-q", "-m", subject)
        self.git("push", "-q", "origin", branch)

    def tag(self, name, *options):
        self.git("tag", *options, name)
        self.git("push", "-q", "--force", "origin", f"refs/tags/{name}")

    def publish(self, tag, **environment):
        self.run(str(self.sources / "tools/publish-release.sh"), tag, **environment)

    def failure(self, tag, reason, **environment):
        try:
            self.publish(tag, **environment)
        except CheckFailure as failure:
            return [] if reason in str(failure) else [f"{tag}: failed without {reason!r}: {failure}"]
        return [f"{tag}: published, expected a failure with {reason!r}"]

    def remote(self):
        """Everything a publication can change outside the clone."""
        refs = self.git("--git-dir", str(self.origin), "for-each-ref")
        return refs, {path.name: path.read_bytes() for path in self.releases.iterdir()}

    def rejection(self, tag, reason, **environment):
        before = self.remote()
        errors = self.failure(tag, reason, **environment)
        return errors if self.remote() == before else [*errors, f"{tag}: rejected after a remote change"]

    def branch(self):
        """Files of branch release and the subjects of its commits, newest first."""
        output = self.directory / "branch"
        shutil.rmtree(output, ignore_errors=True)
        self.git("clone", "-q", "--branch", "release", str(self.origin), str(output))
        return generated_files(output), self.git("-C", str(output), "log", "--format=%s").splitlines()

    def errors(self, version, notes, history):
        """Differences of the published state from the packages built from the current sources."""
        expected = build(self.directory / "expected", "--version", version, sources=self.sources)
        with tarfile.open(self.releases / f"v{version}.tar.gz") as archive:
            archived = {member.name: archive.extractfile(member).read() for member in archive if member.isfile()}
        listed = (self.releases / f"v{version}.md").read_text(encoding="utf-8")
        published = json.loads((self.releases / "releases.json").read_text(encoding="utf-8"))
        checks = {
            "content or history of branch release": self.branch() == (expected, history),
            "archive": archived == {f"orch-{version}/{path}": content for path, content in expected.items()},
            "commit list": re.findall(r"^- (.+) \([0-9a-f]+\)$", listed, re.MULTILINE) == notes,
            "published release": published[0]["tag_name"] == f"v{version}",
        }
        return [f"v{version}: wrong {name}" for name, passed in checks.items() if not passed]


def check():
    with temporary_directory() as directory:
        origin = Publication(Path(directory).resolve())
        origin.commit("First")
        origin.commit("Second")
        origin.tag("v0.9.0")
        origin.publish("v0.9.0")
        errors = origin.errors("0.9.0", ["Second", "First"], ["Release 0.9.0"])

        origin.commit("Third")
        origin.tag("v0.9.5")
        origin.tag("v0.10.0", "-a", "-m", "Annotated")
        errors += origin.failure("v0.10.0", "stub: create refused", STUB_GH_FAIL="create")
        errors += origin.rejection("v0.9.5", "lower than the previous release 0.10.0")
        origin.publish("v0.10.0")
        errors += origin.errors("0.10.0", ["Third"], ["Release 0.10.0", "Release 0.9.0"])

        completed = origin.remote()
        origin.publish("v0.10.0")
        if origin.remote() != completed:
            errors.append("a second run of a completed tag changed the remote")

        for tag in ("0.11.0", "v0.11", "v0.11.0-rc1", "v0.011.0"):
            errors += origin.rejection(tag, "does not have the form")
        origin.commit("Fourth")
        origin.tag("v0.11.0")
        errors += origin.rejection("v0.11.0", "stub: list refused", STUB_GH_FAIL="list")
        errors += origin.rejection("v0.10.0", "not the one of tag")
        origin.tag("v0.10.0", "--force")
        errors += origin.rejection("v0.10.0", "with other content")
        origin.commit("Outside master", branch="side")
        origin.tag("v0.12.0")
        errors += origin.rejection("v0.12.0", "is not in master")

        origin.git("checkout", "-q", "v0.9.5")
        origin.git("--git-dir", str(origin.origin), "update-ref", "-d", "refs/heads/release")
        errors += origin.rejection("v0.9.5", "lower than the previous release 0.10.0")
        return errors

#!/usr/bin/env python3
"""Replay a held-out syntax stream against two Vepo CLI builds.

    python3 oracle.py /path/to/control/vepo /path/to/candidate/vepo

The only fixture writer is the control CLI. Both observers see the same saved
IDs and live mutations. Requires Python 3.10+, Git, and a local POSIX filesystem.

The stream was written against d6036f20, where an unreadable path made its whole
input unavailable. Builds with per-file availability add a `files` array to
such a row. Both shapes are accepted. For the newer one only the failed paths
are checked against the summary error, not the bytes of readable siblings.
"""

import argparse
from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
from queue import Empty, Queue
import re
import subprocess
import tempfile
from threading import Thread

TIMEOUT = 20
FULL_ID = re.compile(r"[0-9a-f]{64}")
ABSENT_ID = "f" * 64

# Literal UTF-8 input and independently computed BLAKE3 (Rust blake3 crate).
SOURCES = {
    "anchor": ("fn anchor() {}\n", "5aa4afcdd468eb23878aac8673183d6c19cef25ed29ffb0bfe7adca587f1e5cb"),
    "old_core": ("// é ahead\nfn stable() {}\n", "16834b4ce127923ace08c8c4a60acde3db7f9db5035069227fd94ee86731c12b"),
    "new_core": ("// é ahead\nfn invalid(\n", "9e44dd16f039f96c8bb9a54c8316a8bf191725c61534585f96eeaf7179baddfb"),
    "edited_core": ("fn from_left() {}\n", "64de4267a5cdb65b7be8a8c91e693cb73f6884818fd816c19ac517a7d156dff6"),
    "draft_core": ("fn with_draft(\n", "e889cc6e3fa9a66dd7d718d4e954ac9dba8c9fc4af36124b2ec0c22efc14be0e"),
    "isolated": ("fn isolated_file() {}\n", "5b00992aad8bbe4907949ef416d8da85885c5b0ac5d7f8bccbb48dd83d1594ff"),
    "shared": ("fn same_mode_bytes() {}\n", "29337983b37ce9e02e410b787b64a0b2bf38f9634d99cc97fc018509042e951f"),
    "typed": ("export const n: number = 3;\n", "6e3705f1dc0182ce165bdc6bd84fc35a445f7372f7d19845c812455c5231fbf1"),
    "plain": ("export const n = 3;\n", "af89ea0a65f4c4e1e672c6021498a8eeb68f93491112f8a67fd50d3dd2dd75fb"),
    "child": ("fn new_nested() {}\n", "cf0b39a0c311d840ba9f10cb30204dc4ba64daa2125a8180f9f061424c4450cb"),
    "old_child": ("fn retired_nested() {}\n", "5756f7a528c30bfcf6978e74bc81be7405a87cf57520ae20b9f9e29951effcfc"),
    "leaf": ("fn new_leaf() {}\n", "05f6ed23e6d61ff2c4e3fc9dfe9fcaaf2e4b2ed9888a68e406a5a8ade1600e17"),
    "created": ("fn created() {}\n", "84dc3c26f627f97e5255792be51155045dfbaf5e977528ef8419a1c15d5cc3ef"),
    "recreated": ("fn reused_old_path(\n", "54a70f40307957c22f17fd149e8f244dea367dd21108d2713bcd7ef413d3a3a1"),
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON response key {key!r}")
        result[key] = value
    return result


def decode(text):
    return json.loads(text, object_pairs_hook=unique_object)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


class Fixture:
    def __init__(self, root, control):
        self.repo = root / "repo"
        self.repo.mkdir()
        private_home = root / "home"
        private_home.mkdir()
        self.env = {
            "HOME": str(private_home),
            "XDG_CONFIG_HOME": str(private_home / "config"),
            "XDG_CACHE_HOME": str(private_home / "cache"),
            "XDG_DATA_HOME": str(private_home / "data"),
            "PATH": os.environ.get("PATH", os.defpath),
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_DATE": "2025-01-02T00:00:00Z",
            "GIT_COMMITTER_DATE": "2025-01-02T00:00:00Z",
        }
        self.control = control

    def command(self, binary, *args, stdin=None):
        result = subprocess.run(
            [binary, *args], cwd=self.repo, env=self.env, input=stdin,
            capture_output=True, encoding="utf-8", timeout=TIMEOUT,
        )
        require(result.returncode == 0, f"{args}: {result.stderr.rstrip()}")
        return result.stdout

    def git(self, *args):
        return self.command("git", *args).strip()

    def vepo(self, *args, stdin=None):
        return self.command(self.control, *args, stdin=stdin)

    def write(self, path, source):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(SOURCES[source][0].encode("utf-8"))

    def save(self, target, path, source):
        self.vepo("edit", target, path, "--stdin", stdin=SOURCES[source][0])

    def pin(self, target):
        data = decode(self.vepo("read", target, "anchor.rs", "--json"))
        ident = data["delta_id"]
        require(FULL_ID.fullmatch(ident) and ident != ABSENT_ID, f"bad fixture ID: {ident}")
        return ident

    def draft(self, *args, stdin=None):
        reply = decode(self.vepo("draft", *args, stdin=stdin))
        token = reply["heads"][0]["token"]
        require(isinstance(token, str) and token, f"bad draft reply: {reply}")
        return {"name": "private", "token": token}

    def prepare(self):
        self.git("init", "-qb", "main")
        self.git("config", "user.name", "Held-out fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.filemode", "true")
        for path, source in {
            "anchor.rs": "anchor", "core.rs": "old_core",
            "mode.rs": "shared", "same.rs": "shared", "isolated.rs": "isolated",
            "typed.ts": "typed", "typed.js": "typed", "shape": "leaf",
            "package.rs/old.rs": "old_child",
        }.items():
            self.write(path, source)
        (self.repo / "mode.rs").chmod(0o755)
        (self.repo / "alias.rs").symlink_to("core.rs")
        (self.repo / "binary.rs").write_bytes(b"// invalid UTF-8: \xff\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "original base")
        old_base = self.git("rev-parse", "HEAD")
        self.vepo("init")
        self.vepo("new", "old", "--base", old_base)
        ids = {"old": self.pin("old")}

        self.write("core.rs", "new_core")
        (self.repo / "mode.rs").chmod(0o644)
        self.git("add", "core.rs", "mode.rs")
        self.git("commit", "-qm", "advanced base with mode and content changes")
        self.vepo("new", "new")
        ids["new"] = self.pin("new")

        self.vepo("fork", "old", "work")
        self.save("work", "core.rs", "edited_core")
        self.save("work", "nested/café.rs", "created")
        ids["edited"] = self.pin("work")
        self.vepo("mv", "work", "mode.rs", "tools/moved.rs")
        self.vepo("mv", "work", "alias.rs", "tools/alias.rs")
        self.vepo("rm", "work", "shape")
        self.save("work", "shape/child.rs", "child")
        self.vepo("rm", "work", "package.rs/old.rs")
        self.save("work", "package.rs", "leaf")
        ids["moved"] = self.pin("work")
        self.save("work", "mode.rs", "recreated")
        self.save("work", "typed.js", "plain")
        ids["recreated"] = self.pin("work")

        self.vepo("fork", "old", "sibling")
        self.save("sibling", "independent.rs", "created")
        ids["sibling"] = self.pin("sibling")
        require(len(set(ids.values())) == len(ids), f"fixture collapsed distinct IDs: {ids}")

        # Dirtied checkout versions would change success, error or executable metadata.
        self.write("core.rs", "draft_core")
        self.write("mode.rs", "shared")
        (self.repo / "mode.rs").chmod(0o755)
        self.write("typed.js", "plain")
        self.write("host_only.rs", "anchor")
        return ids

    def loose_object(self, path):
        oid = self.git("rev-parse", f"HEAD:{path}")
        result = self.repo / ".git" / "objects" / oid[:2] / oid[2:]
        require(result.is_file(), f"fixture object is not loose: {result}")
        return result


class Stream:
    def __init__(self, binary, fixture, label):
        self.binary = binary
        self.fixture = fixture
        self.label = label
        self.lines = Queue()

    def __enter__(self):
        self.stderr = tempfile.TemporaryFile()
        self.process = subprocess.Popen(
            [self.binary, "syntax", "--stream"], cwd=self.fixture.repo,
            env=self.fixture.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=self.stderr, encoding="utf-8", text=True, bufsize=1,
        )
        self.reader = Thread(target=self.read_stdout, daemon=True)
        self.reader.start()
        return self

    def __exit__(self, *_):
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=TIMEOUT)
        self.reader.join(TIMEOUT)
        self.process.stdin.close()
        self.process.stdout.close()
        self.stderr.close()

    def read_stdout(self):
        try:
            for line in self.process.stdout:
                self.lines.put(line)
        except Exception as exc:
            self.lines.put(exc)
        finally:
            self.lines.put(None)

    def receive(self, name):
        try:
            line = self.lines.get(timeout=TIMEOUT)
        except Empty as exc:
            raise RuntimeError(f"{self.label} {name}: timed out waiting for a flushed response") from exc
        if isinstance(line, Exception):
            raise RuntimeError(f"{self.label} {name}: stdout reader failed") from line
        return line

    def send(self, line):
        self.process.stdin.write(line + "\n")
        self.process.stdin.flush()

    def response(self, name):
        line = self.receive(name)
        require(line is not None and line.endswith("\n"), f"{self.label} {name}: missing complete response")
        reply = decode(line)
        require(isinstance(reply, dict), f"{self.label} {name}: expected response object")
        return reply

    def finish(self):
        self.process.stdin.close()
        require(self.receive("EOF") is None, f"{self.label}: unexpected extra response")
        status = self.process.wait(timeout=TIMEOUT)
        self.stderr.seek(0)
        require(status == 0, f"{self.label}: exited {status}: {self.stderr.read()!r}")


@dataclass(frozen=True)
class File:
    path: str
    source: str
    executable: bool = False
    line: int | None = None

    def verify(self, row):
        language = {".rs": "Rust", ".ts": "TypeScript", ".js": "JavaScript"}[Path(self.path).suffix]
        require(row["path"] == self.path, f"wrong file occurrence: {row}")
        require(row["language"] == language, f"wrong grammar: {row}")
        require(row["digest"] == SOURCES[self.source][1], f"wrong bytes for {self.source}: {row}")
        require(row["executable"] is self.executable, f"wrong executable mode: {row}")
        if self.line is None:
            require(row["issue"] is None, f"unexpected diagnostic: {row}")
        else:
            issue = row["issue"]
            require(isinstance(issue, dict), f"missing diagnostic: {row}")
            require(issue["line"] == self.line, f"wrong diagnostic line: {row}")
            require(type(issue["byte_column"]) is int and issue["byte_column"] > 0, f"bad column: {row}")
            require(isinstance(issue["message"], str) and issue["message"], f"bad diagnostic: {row}")


@dataclass(frozen=True)
class Outcome:
    delta_id: str | None
    files: tuple = ()
    draft: dict | None = None
    unavailable: str | None = None

    def verify(self, row):
        require(row["delta_id"] == self.delta_id, f"wrong saved ID binding: {row}")
        require(row["draft"] == self.draft, f"wrong draft token binding: {row}")
        if self.unavailable is not None:
            require(row["status"] == "unavailable", f"input failed open: {row}")
            require(self.unavailable.casefold() in row["error"].casefold(), f"wrong unavailable reason: {row}")
            # An input that opened reports each requested path. Only the
            # paths that could not be read carry an error, and the summary
            # names every one of them. Readable siblings are not asserted here.
            if "files" in row:
                lost = [f"{file['path']}: {file['error']}" for file in row["files"] if "error" in file]
                require(lost and row["error"] == "; ".join(lost), f"inconsistent path failures: {row}")
                require(all("error" in file or FULL_ID.fullmatch(file["digest"]) for file in row["files"]),
                        f"bad sibling diagnostic: {row}")
            return
        status = "parse_error" if any(file.line is not None for file in self.files) else "clean"
        require(row["status"] == status and "error" not in row, f"wrong result category: {row}")
        for expected, actual in zip(self.files, row["files"], strict=True):
            expected.verify(actual)


class Replay:
    def __init__(self, streams):
        self.streams = streams
        self.cases = 0
        self.rows = 0
        self.rejections = 0

    def exchange(self, name, line, *, expected=None, error=None, parses=None):
        for stream in self.streams:
            stream.send(line)
        replies = [stream.response(name) for stream in self.streams]
        for stream, response in zip(self.streams, replies, strict=True):
            try:
                if error is not None:
                    require("report" not in response, "rejected request returned a report")
                    require(error.casefold() in response["error"].casefold(), f"wrong rejection: {response}")
                else:
                    require("error" not in response, f"accepted request returned an error: {response}")
                    report = response["report"]
                    require(report["tool"] == "tree-sitter", f"wrong parser identity: {report}")
                    for wanted, row in zip(expected, report["results"], strict=True):
                        wanted.verify(row)
                    require(type(response["parses"]) is int and response["parses"] >= 0,
                            f"invalid parse count: {response}")
                    if parses is not None:
                        require(response["parses"] == parses, f"wrong parse count: {response}")
            except (KeyError, TypeError, RuntimeError, ValueError) as exc:
                raise RuntimeError(f"{stream.label} {name}: {exc}") from exc
        for key in ("report", "error", "parses"):
            require(canonical(replies[0].get(key)) == canonical(replies[1].get(key)),
                    f"{name}: different {key}\ncontrol: {replies[0]}\ncandidate: {replies[1]}")
        self.cases += 1
        if expected is not None:
            self.rows += len(expected)
        else:
            self.rejections += 1

    def request(self, name, paths, deltas, expected, *, drafts=(), parses=None):
        line = canonical({"paths": paths, "deltas": deltas, "drafts": drafts})
        self.exchange(name, line, expected=expected, parses=parses)


def run(replay, fixture, ids):
    old, new = ids["old"], ids["new"]
    edited, moved = ids["edited"], ids["moved"]
    recreated, sibling = ids["recreated"], ids["sibling"]
    ask = replay.request

    anchor = File("anchor.rs", "anchor")
    mode = File("mode.rs", "shared", executable=True)
    moved_mode = File("tools/moved.rs", "shared", executable=True)
    core_old = File("core.rs", "old_core")
    core_new = File("core.rs", "new_core", line=2)
    core_edited = File("core.rs", "edited_core")
    core_draft = File("core.rs", "draft_core", line=1)
    typed = File("typed.ts", "typed")
    javascript_error = File("typed.js", "typed", line=1)
    javascript_clean = File("typed.js", "plain")

    def available(ident, *files, draft=None):
        return Outcome(ident, files, draft)

    def unavailable(ident, reason, *, draft=None):
        return Outcome(ident, draft=draft, unavailable=reason)

    base_paths = ["mode.rs", "core.rs", "same.rs", "mode.rs"]
    base_ids = [new, old, edited, sibling, old]
    base_expected = [
        available(new, File("mode.rs", "shared"), core_new, File("same.rs", "shared"),
                  File("mode.rs", "shared")),
        available(old, mode, core_old, File("same.rs", "shared"), mode),
        available(edited, mode, core_edited, File("same.rs", "shared"), mode),
        available(sibling, mode, core_old, File("same.rs", "shared"), mode),
        available(old, mode, core_old, File("same.rs", "shared"), mode),
    ]
    ask("different bases with repeated paths and revisions", base_paths, base_ids, base_expected,
        parses=4)
    ask("reversed base order", base_paths[::-1], base_ids[::-1],
        [Outcome(row.delta_id, row.files[::-1]) for row in base_expected[::-1]], parses=0)

    ask("same bytes in distinct grammars", ["typed.js", "typed.ts", "typed.js"],
        [recreated, moved, new],
        [available(recreated, javascript_clean, typed, javascript_clean),
         available(moved, javascript_error, typed, javascript_error),
         available(new, javascript_error, typed, javascript_error)], parses=3)
    ask("source path moved then recreated", ["mode.rs", "anchor.rs"], [moved, old, recreated, new],
        [unavailable(moved, "mode.rs"), available(old, mode, anchor),
         available(recreated, File("mode.rs", "recreated", line=1), anchor),
         available(new, File("mode.rs", "shared"), anchor)])
    ask("destination exists only after move", ["tools/moved.rs"], [old, moved, recreated, new],
        [unavailable(old, "tools/moved.rs"), available(moved, moved_mode),
         available(recreated, moved_mode), unavailable(new, "tools/moved.rs")])
    ask("leaf replaced by directory", ["shape/child.rs"], [old, moved, recreated, new],
        [unavailable(old, "shape/child.rs"), available(moved, File("shape/child.rs", "child")),
         available(recreated, File("shape/child.rs", "child")), unavailable(new, "shape/child.rs")])
    ask("directory replaced by leaf", ["package.rs"], [moved, old, recreated],
        [available(moved, File("package.rs", "leaf")), unavailable(old, "package.rs"),
         available(recreated, File("package.rs", "leaf"))])
    ask("former descendant", ["package.rs/old.rs"], [old, moved, new],
        [available(old, File("package.rs/old.rs", "old_child")),
         unavailable(moved, "package.rs/old.rs"),
         available(new, File("package.rs/old.rs", "old_child"))])
    ask("new UTF-8 path", ["nested/café.rs"], [edited, sibling, moved],
        [available(edited, File("nested/café.rs", "created")),
         unavailable(sibling, "nested/café.rs"), available(moved, File("nested/café.rs", "created"))])

    ask("moved symlink stays unavailable", ["anchor.rs", "tools/alias.rs"], [moved, old, recreated],
        [unavailable(moved, "symlink"), unavailable(old, "tools/alias.rs"),
         unavailable(recreated, "symlink")], parses=0)
    ask("unmoved link and missing former path", ["alias.rs"], [new, moved, old],
        [unavailable(new, "symlink"), unavailable(moved, "alias.rs"), unavailable(old, "symlink")])
    ask("non-UTF-8 input", ["binary.rs", "core.rs"], [old, new],
        [unavailable(old, "invalid draft text"), unavailable(new, "invalid draft text")], parses=0)
    ask("missing input never reads checkout", ["host_only.rs"], [old, recreated],
        [unavailable(old, "host_only.rs"), unavailable(recreated, "host_only.rs")])
    ask("one missing revision does not mask available neighbors", ["core.rs"], [new, ABSENT_ID, old],
        [available(new, core_new), unavailable(ABSENT_ID, ABSENT_ID), available(old, core_old)],
        parses=0)

    first = fixture.draft("start", "private", "--from", recreated)
    ask("draft pinned to moved snapshot", ["core.rs", "tools/moved.rs"], [edited],
        [unavailable(edited, "tools/moved.rs"), available(recreated, core_edited, moved_mode, draft=first)],
        drafts=[first], parses=0)
    current = fixture.draft("edit", "private", "--token", first["token"], stdin=canonical([{
        "path": "core.rs", "start_byte": 0, "end_byte": len(SOURCES["edited_core"][0].encode("utf-8")),
        "content": SOURCES["draft_core"][0],
    }]))
    require(current != first, "fixture draft did not advance")
    draft_paths = ["core.rs", "tools/moved.rs", "core.rs"]
    ask("stale token beside valid draft and saved view", draft_paths, [recreated],
        [available(recreated, core_edited, moved_mode, core_edited),
         unavailable(None, "token", draft=first),
         available(recreated, core_draft, moved_mode, core_draft, draft=current)],
        drafts=[first, current], parses=1)
    undone = fixture.draft("undo", "private", "--token", current["token"])
    require(undone not in [first, current], "fixture draft undo reused an old token")
    ask("undo invalidates both earlier draft tokens", draft_paths, [],
        [unavailable(None, "token", draft=current),
         available(recreated, core_edited, moved_mode, core_edited, draft=undone),
         unavailable(None, "token", draft=first)],
        drafts=[current, undone, first], parses=0)
    fixture.vepo("draft", "drop", "private", "--token", undone["token"])
    ask("dropped draft cannot reuse a cached parse", ["core.rs"], [old],
        [available(old, core_old), unavailable(None, "private", draft=undone)], drafts=[undone],
        parses=0)

    for name, line, error in [
        ("partial JSON", "{", "EOF"),
        ("duplicate paths member", f'{{"deltas":["{old}"],"paths":["core.rs"],"paths":["mode.rs"]}}',
         "duplicate field"),
        ("symbolic ref in ID field", canonical({"paths": ["core.rs"], "deltas": ["old"]}), "64-hex"),
        ("upward path", canonical({"paths": ["../core.rs"], "deltas": [old]}), "path"),
        ("unknown grammar", canonical({"paths": ["shape"], "deltas": [old]}), "language"),
        ("no revisions", canonical({"paths": ["core.rs"]}), "draft"),
    ]:
        replay.exchange(name, line, error=error)
        ask(f"recovery after {name}", ["core.rs"], [old, new],
            [available(old, core_old), available(new, core_new)], parses=0)

    isolated = File("isolated.rs", "isolated")
    ask("warm the loose Git blob", ["isolated.rs"], [old, new],
        [available(old, isolated), available(new, isolated)], parses=1)
    loose = fixture.loose_object("isolated.rs")
    held = loose.with_name(loose.name + ".held-out-hidden")
    loose.rename(held)
    try:
        ask("missing loose Git blob after a successful request", ["isolated.rs"], [old, new, moved],
            [unavailable(old, "missing Git object"), unavailable(new, "missing Git object"),
             unavailable(moved, "missing Git object")], parses=0)
        ask("unrelated objects survive storage failure", ["core.rs"], [old, new],
            [available(old, core_old), available(new, core_new)], parses=0)
    finally:
        held.rename(loose)
    ask("object restoration is visible to the same streams", ["isolated.rs"], [new, old],
        [available(new, isolated), available(old, isolated)], parses=0)
    ask("repeat original request after all faults", base_paths, base_ids, base_expected, parses=0)


def binary_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as reader:
        for block in iter(lambda: reader.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    control, candidate = [path.resolve(strict=True) for path in (args.control, args.candidate)]
    control_sha, candidate_sha = binary_sha256(control), binary_sha256(candidate)
    with tempfile.TemporaryDirectory(prefix="vepo-syntax-oracle-") as scratch, ExitStack() as stack:
        fixture = Fixture(Path(scratch), control)
        ids = fixture.prepare()
        streams = [stack.enter_context(Stream(bin_path, fixture, label))
                   for bin_path, label in [(control, "control"), (candidate, "candidate")]]
        replay = Replay(streams)
        run(replay, fixture, ids)
        for stream in streams:
            stream.finish()
    print(canonical({
        "status": "pass", "requests": replay.cases, "rows": replay.rows,
        "malformed_requests": replay.rejections, "saved_delta_ids": ids,
        "control_sha256": control_sha, "candidate_sha256": candidate_sha,
    }))


if __name__ == "__main__":
    main()

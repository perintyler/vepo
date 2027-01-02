"""Run python3 -IB examples/integration/clients.py /absolute/path/to/vepo."""

from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import select
import socket
import subprocess as sp
import sys
import tempfile


CONFIG = 'backend = "auto"\n'
PYTHON = str(Path(sys.executable).resolve())


def tree(task):
    return {"task": task, "lib": "shared", "vepo.toml": CONFIG}


def check(root):
    # Observe the actual private checkout, including any unexpected files.
    files = {p.name: p.read_text() for p in Path.cwd().iterdir()
             if p.name not in (".git", ".vepo")}
    with (root / "runs").open("a") as log:
        print(json.dumps(files), file=log)
    assert all(not (Path(name).stat().st_mode & 0o111) for name in files)
    task = files["task"]
    if task != "stable":
        with socket.socket(socket.AF_UNIX) as gate:
            gate.settimeout(60)
            gate.connect(str(root / "gate"))
            gate.sendall(task.encode())
            assert gate.recv(1) == b"+"
    # Leave the same filename behind on every run, even the superseded one.
    scratch = Path(tempfile.gettempdir())
    assert all(Path(os.environ[key]) == scratch for key in ("TMPDIR", "TMP", "TEMP"))
    (scratch / "marker").touch(exist_ok=False)
    with socket.socket(socket.AF_UNIX) as probe:
        probe.bind(str(scratch / "probe.sock"))
    with (root / "scratch").open("a") as log:
        print(scratch, file=log)
    return 17 if task == "broken" else 0


def readable(stream):
    if not select.select([stream], [], [], 30)[0]:
        raise TimeoutError("response")


def line(stream):
    readable(stream)
    data = stream.readline()
    if not data:
        raise EOFError("unexpected disconnect")
    return data


class Calls:
    def __init__(self, reader, writer):
        self.reader = reader
        self.writer = writer
        self.responses = {}

    def send(self, number, name, **arguments):
        request = dict(id=number, jsonrpc="2.0", method="tools/call",
                       params=dict(name=name, arguments=arguments))
        self.writer.write((json.dumps(request) + "\n").encode())
        self.writer.flush()

    def receive(self, number):
        while number not in self.responses:
            reply = json.loads(line(self.reader))
            result = reply["result"]
            assert not result.get("isError"), reply
            body = result["structuredContent"]
            info = body["integration"]
            assert info["publication_eligible"] is False
            assert json.loads(result["content"][0]["text"])["integration"] == info
            self.responses[reply["id"]] = body
        return self.responses.pop(number)

    def read(self, number, delta):
        self.send(number, "vepo_read", delta=delta, path="task")
        return self.receive(number)

    def waiting(self, number):
        self.send(number, "vepo_status", wait_for_integration=True)
        # A later reply on this connection proves that the wait was admitted.
        body = self.read(number + 1, "author")
        assert number not in self.responses
        return body


def script(role, calls, original, shared):
    # IDs collide across sockets on purpose. Stdio has one request namespace.
    if role == "review":
        yield calls.read(1, "author")
        yield calls.read(2, "stable")
        yield calls.read(3, "stable")
        if shared:
            # Saturate this peer while the checker is gated. A rejected wait
            # must leave cancellations and ordinary reads usable.
            for number in range(4, 21):
                calls.send(number, "vepo_status", wait_for_integration=True)
            busy = json.loads(line(calls.reader))
            assert busy["id"] == 20 and busy["error"]["code"] == -32000, busy
            cancel = dict(jsonrpc="2.0", method="notifications/cancelled",
                          params=dict(requestId=4))
            calls.writer.write((json.dumps(cancel) + "\n").encode())
            calls.writer.flush()
            cancelled = json.loads(line(calls.reader))
            assert cancelled["id"] == 4, cancelled
            yield calls.read(21, "author")  # Disconnect with 15 waits pending.
    elif role == "wait":
        number = 1 if shared else 11
        yield calls.waiting(number)
        yield calls.receive(number)
        yield calls.waiting(number + 3)
        # Synchronize on the existing reply without consuming it or sending a request.
        readable(calls.reader)
        yield None
        yield calls.receive(number + 3)
    elif role == "edit":
        number = 1 if shared else 21
        calls.send(number, "vepo_edit", delta="author", path="task", content="broken",
                   expected_delta_id=original)
        yield calls.receive(number)
        yield calls.read(number + 1, "author")
        yield calls.read(number + 2, "lib")


def client(address, role, original):
    with socket.socket(socket.AF_UNIX) as peer:
        peer.connect(address)
        with peer.makefile("rwb", buffering=0) as stream:
            steps = script(role, Calls(stream, stream), original, True)
            # The fixture advances scripts at barriers. Each client speaks MCP directly.
            for _ in sys.stdin:
                print(json.dumps(next(steps)), flush=True)


@contextmanager
def process(args, repo, env):
    with sp.Popen(args, cwd=repo, env=env, stdin=sp.PIPE, stdout=sp.PIPE, bufsize=0) as proc:
        try:
            yield proc
            proc.stdin.close()
            assert proc.wait(timeout=15) == 0
        finally:
            if proc.poll() is None:
                proc.kill()


@contextmanager
def held(listener, task):
    conn, _ = listener.accept()
    with conn:
        conn.settimeout(30)
        with conn.makefile("rb") as stream:
            assert stream.read(len(task)) == task.encode()
        try:
            yield
        finally:
            conn.sendall(b"+")


def exercise(root, binary, shared):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1",
               GIT_AUTHOR_DATE="2000-01-01T00:00:00Z", GIT_COMMITTER_DATE="2000-01-01T00:00:00Z")

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, text=True, timeout=30).strip()

    run("git", "init", "-qb", "main")
    for path, content in (tree("base") | {"lib": "base"}).items():
        (repo / path).write_text(content)
    run("git", "add", ".")
    run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "fixture")
    target = run("git", "rev-parse", "HEAD")
    run(binary, "init")
    ids = {}
    for name, path, value in [("stable", "task", "stable"), ("author", "task", "old"),
                              ("lib", "lib", "shared")]:
        run(binary, "new", name)
        before = json.loads(run(binary, "read", name, path, "--json"))
        receipt = json.loads(run(
            binary, "edit", name, path, "--expected-delta-id", before["delta_id"],
            "--replace", "base", "--with", value, "--json"))
        assert receipt["target"] == name and receipt["previous_delta_id"] == before["delta_id"], receipt
        assert receipt["ops_count"] > 0 and receipt["submission"] is None, receipt
        assert len(receipt["delta_id"]) == 64 and receipt["delta_id"] != before["delta_id"], receipt
        ids[name] = receipt["delta_id"]

    source = root / "clients.py"
    source.write_bytes(Path(__file__).read_bytes())
    plan = root / "plan.json"
    plan.write_text(json.dumps(dict(groups=[["stable", "author"], ["lib"]],
                                    target_ref="refs/heads/main", inputs=[str(source)],
                                    command=[PYTHON, "-IB", str(source), "--check"])))
    address = root / "session"
    command = [binary, "mcp", "--integrate", plan]
    if shared:
        command.extend(["--listen", address])

    def rows(body):
        result = body["integration"]["candidates"]
        assert len(result) == 2, result
        for row, name in zip(result, ("stable", "author")):
            assert row["names"] == [name, "lib"] and row["ids"] == [ids[name], ids["lib"]], row
            assert row["target"] == target and row["publication_eligible"] is False, row
            assert row["profile"] == result[0]["profile"], row
            if row["status"] == "pending":
                assert not row.get("verified"), row
                continue
            inputs = row["build_inputs"]
            assert row["pinned_delta_ids"] == inputs["pinned_delta_ids"] == row["ids"], row
            assert row["base_oid"] == inputs["base_oid"] == target, row
            assert row["profile"] == inputs["profile"], row
            assert row["delta_id"] == inputs["delta_id"] and row["delta_id"], row
            assert row["input_digest"] == inputs["projected_digest"] and row["input_digest"], row
            assert row["runner_mutated_inputs"] is False, row
            passed = name == "stable"
            assert row["verified"] is passed and row["exit_code"] == (0 if passed else 17), row
            assert row["status"] == ("passed" if passed else "failed"), row
        return result

    def read(step, name, content):
        body = step()
        assert body["content"] == content and body["delta_id"] == ids[name], body
        return rows(body)

    peers = {}
    with socket.socket(socket.AF_UNIX) as listener, process(command, repo, env) as owner, ExitStack() as clients:
        listener.bind(str(root / "gate"))
        listener.listen()
        listener.settimeout(30)
        if shared:
            assert line(owner.stdout).strip() == b"READY"
        calls = Calls(owner.stdout, owner.stdin)

        def start(role):
            if not shared:
                return script(role, calls, ids["author"], False).__next__
            proc = clients.enter_context(process(
                [PYTHON, "-IB", source, "--client", address, role, ids["author"]], repo, env))
            peers[role] = proc

            def advance():
                proc.stdin.write(b"+\n")
                return json.loads(line(proc.stdout))
            return advance

        review, wait, edit = map(start, ("review", "wait", "edit"))
        pids = [p.pid for p in peers.values()]
        if shared:
            assert len(set(pids)) == 3
        initial = read(review, "author", "old")
        with held(listener, "old"):
            # The first completed result must be visible without any status call.
            stable, old = read(review, "stable", "stable")
            assert stable["status"] == "passed" and old["status"] == "pending"
            assert old == initial[1]
            assert read(wait, "author", "old") == [stable, old]
            saved = edit()
            assert saved["parent_delta_id"] == ids["author"] != saved["delta_id"]
            ids["author"] = saved["delta_id"]
            pending = rows(saved)
            assert pending[0] == stable and pending[1]["status"] == "pending"
            assert rows(wait()) == read(review, "stable", "stable") == pending
        # The old pass has now returned to the worker. It must never apply to the new ID.
        with held(listener, "broken"):
            assert read(wait, "author", "broken") == pending
            if shared:
                assert read(review, "author", "broken") == pending
                reviewer = peers['review']
                reviewer.stdin.close()
                assert reviewer.wait(timeout=15) == 0
        assert wait() is None  # Reply ready. The editor has never called status.
        final = read(edit, "author", "broken")
        assert final[0] == stable and final[1]["status"] == "failed"
        assert rows(wait()) == read(edit, "lib", "base") == final
        if shared:
            assert read(start("review"), "author", "broken") == final
        # Job cleanup must run before owner shutdown, on both transports.
        scratch = (root / "scratch").read_text().splitlines()
        assert len(scratch) == len(set(scratch)) == 3 and not any(Path(p).exists() for p in scratch)
    assert not address.exists()
    runs = [json.loads(data) for data in (root / "runs").read_text().splitlines()]
    assert runs == [tree(task) for task in ("stable", "old", "broken")], runs
    refs = json.loads(run(binary, "status", "--json"))["deltas"]
    assert {d["name"]: d["id"] for d in refs} == ids and all(d["base_oid"] == target for d in refs)
    assert run("git", "rev-parse", "HEAD") == target
    assert not run("git", "status", "--porcelain", "--untracked-files=no")
    print(json.dumps(dict(mode="shared" if shared else "stdio", clients=pids, runs=runs,
                          superseded=old, final=final)), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(check(Path(__file__).parent))
    if sys.argv[1:2] == ["--client"]:
        sys.exit(client(*sys.argv[2:]))
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    for share in (False, True):
        with tempfile.TemporaryDirectory(dir="/tmp") as temp:
            exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True), share)

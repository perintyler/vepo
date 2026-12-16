"""Untimed round trips through a supplied Vepo binary. Uses a fresh, offline temporary repo."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import os
import subprocess as sp
import sys
from pieces import Source, span, splice, read, lines


def run(binary, tmp):
    repo = tmp / "fixture"
    repo.mkdir()
    env = dict(HOME=str(tmp), TMPDIR=str(tmp), PATH=os.environ["PATH"],
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
               GIT_TERMINAL_PROMPT="0", VEPO_NO_TELEMETRY="1")
    def invoke(*args, data=None):
        proc = sp.run(args, cwd=repo, env=env, input=data, capture_output=True, timeout=45)
        if proc.returncode:
            raise RuntimeError(proc.stderr.decode(errors="replace"))
        return proc.stdout

    def call(tool, **kw):
        packet = dict(jsonrpc="2.0", id=1, method="tools/call",
                      params=dict(name="vepo_"+tool, arguments=kw))
        resp = json.loads(invoke(binary, "mcp", data=json.dumps(packet).encode()+b"\n"))
        r = resp["result"]
        value = r["content"][0]["text"]
        if r.get("isError"):
            raise ValueError(value)
        return json.loads(value)

    invoke("git", "init", "-q", "-b", "main")
    bases = {"cli.sh": b"#!/bin/sh\necho 41\n", "f.ts": b"export function n() { return 41; }\n",
             "settings.json": b'{\r\n  "value": 41\r\n}\r\n', "text.txt": "新しい 41 😀\nend".encode()}
    modes = {p: "100755" if p == "cli.sh" else "100644" for p in bases}
    stream = b"commit refs/heads/main\ncommitter Fixture <fixture@example.invalid> 1700000000 +0000\ndata 4\nbase\n"
    for path, content in bases.items():
        stream += f"M {modes[path]} inline {path}\ndata {len(content)}\n".encode()+content+b"\n"
    invoke("git", "fast-import", "--quiet", data=stream+b"\ndone\n")
    invoke("git", "read-tree", "HEAD")
    invoke("git", "checkout-index", "-a")
    print("binary", hashlib.sha256(binary.read_bytes()).hexdigest())
    print("base", invoke("git", "rev-parse", "HEAD").decode().strip())
    invoke(binary, "init")
    failures = []
    for task, batch, rename in [("one",False,False), ("batch",True,False),
                                ("move-one",False,True), ("move-batch",True,True),
                                ("draft-one",False,True), ("draft-batch",True,True)]:
        invoke(binary, "new", task)
        if rename:
            invoke(binary, "mv", task, "cli.sh", "renamed.sh")
        expected = {}
        for path, data in bases.items():
            dest = "renamed.sh" if rename and path == "cli.sh" else path
            at = data.index(b"41")
            proposed = splice(span(Source.pin(path, data)), at, at+2, b"100")
            flat = data.replace(b"41", b"100")
            assert read(proposed) == flat
            before = call("read", delta=task, path=dest)
            assert before["content"].encode() == data
            edit = {"path":dest, "replace":"41", "with":"100", "expected_digest":before["digest"]}
            if task.startswith("draft-"):
                # A draft needs only its final bytes lifted, not an ordered replay.
                edit = {"path":dest, "content":read(proposed).decode(), "expected_digest":before["digest"]}
            if batch:
                call("batch_edit", delta=task, edits=[edit])
            else:
                call("edit", delta=task, **edit)
            try:
                call("edit", delta=task, path=dest, expected_digest=before["digest"], content="lost")
            except ValueError as exc:
                assert "STALE_READ" in str(exc)
            else:
                raise AssertionError("stale overwrite")
            actual = call("read", delta=task, path=dest)
            assert actual["content"].encode() == flat, (task, dest, actual)
            line = call("read", delta=task, path=dest, start_line=2, end_line=2)
            assert (line["content"].encode(), line["total_lines"]) == lines(proposed, 2, 2)
            expected[dest] = (modes[path], flat)
        symbol = call("read", delta=task, path="f.ts", symbol="n")
        assert "return 100;" in symbol["content"]
        new = call("grep", delta=task, pattern="return 100;")["matches"]
        old = call("grep", delta=task, pattern="return 41;")["matches"]
        assert len(new) == 1 and new[0]["path"] == "f.ts" and not old, (new,old)
        exported = json.loads(invoke(binary, "export", task, "-b", "fixture/"+task, "--json"))
        assert not exported["pushed"]
        tip = exported["commit"]
        entries = invoke("git", "ls-tree", "-r", tip).decode().splitlines()
        observed = {row.split("\t")[1]:row.split()[0] for row in entries}
        print(task, "MCP contents, ranges, stale refusals OK. Exported modes", sorted(observed.items()))
        if set(expected) != set(observed):
            failures.append((task, "path mismatch"))
        for dest, (mode, data) in expected.items():
            if observed.get(dest) != mode:
                failures.append((task,dest,mode,observed.get(dest)))
            if dest in observed and invoke("git","show",tip+":"+dest) != data:
                failures.append((task,dest,"byte mismatch"))
        for p,data in bases.items():
            assert (repo/p).read_bytes() == data
    print("PASS symbol read and positive/negative grep after each edit sequence")
    invoke(binary, "new", "shared")
    call("edit", delta="shared", path="f.ts", replace="41", **{"with":"100"})
    invoke(binary, "fork", "shared", "left")
    invoke(binary, "fork", "shared", "right")
    call("edit", delta="left", path="f.ts", replace="100", **{"with":"41"})
    call("edit", delta="right", path="text.txt", replace="41", **{"with":"77"})
    invoke(binary, "compose", "left", "right", "--as", "joined", "--fail-on-conflict")
    for name, n, text in [("shared",100,41),("left",41,41),("right",100,77),("joined",41,77)]:
        for path, val in [("f.ts", n), ("text.txt", text)]:
            got = call("read", delta=name, path=path)["content"].encode()
            if got != bases[path].replace(b"41", str(val).encode()):
                failures.append((name,path,"expected",val,"got",got))
    print("Checked shared parent, reverted child, independent child and merged bytes")
    print("Typed export discrepancies", failures)
    return 1 if failures else 0


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    with TemporaryDirectory(prefix="vepo-virtual-test-") as root:
        raise SystemExit(run(Path(sys.argv[1]).resolve(strict=True), Path(root)))


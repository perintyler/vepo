"""Linux acceptance test. Use an isolated temporary repository and the actual CLI/MCP."""
import contextlib
import json
import os
from pathlib import Path
import select as select_io
import shutil
import subprocess
import sys
import tempfile
import time

SOURCE = "producer/src/logging/index.ts"
BUILD = """set -eu
test "$PWD" = /work
grep -q ' /work .* - fuse vepo-' /proc/self/mountinfo
test ! -e .vepo
test ! -e producer/dist
test ! -e .private
echo "$1" >.private
pnpm --dir producer run build
cd client
node check.mjs "$1"
EXPECTED="$1" pnpm run test --reporter=json --outputFile=/tmp/report.json || { cat /tmp/report.json; exit 1; }
node -e 'const r=require("/tmp/report.json"); if (!r.success || r.numTotalTests!==1 || r.numPassedTests!==1) process.exit(1)'
cd ..
if [ "$2" = hold ]; then
    touch .ready
    for i in $(seq 1 2400); do test ! -e .release || break; sleep .05; done
    test -e .release
fi
test "$(cat .private)" = "$1"
cd client
node check.mjs "$1"
"""


def check(binary, tools, lab):
    root = lab / "repo"
    shutil.copytree(Path(__file__).with_name("fixture"), root)
    env = dict(HOME=str(lab), PATH="/usr/bin:/bin", VEPO_PNPM_TOOLS=str(tools),
               GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="fixture", GIT_COMMITTER_NAME="fixture",
               GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_EMAIL="fixture@example.invalid")

    def call(*args, data=None, success=True, receipt=False):
        result = subprocess.run(args, cwd=root, env=env, text=True, input=data,
                                capture_output=True, timeout=150)
        assert (result.returncode == 0) == success, (args, result.stdout, result.stderr)
        return result.stdout if success and not receipt else result.stdout + result.stderr

    call("git", "init", "-q", "-b", "main")
    call("git", "add", ".")
    tree = call("git", "write-tree").strip()
    base = call("git", "commit-tree", tree, "-m", "fixture").strip()
    call("git", "update-ref", "refs/heads/main", base)
    call(binary, "init")
    for name in ("a", "b"):
        call(binary, "new", name)
    # pnpm can silently ignore one unknown selector when others match.
    # A nested manifest is not evidence of membership in the workspace.
    call(binary, "new", "outside")
    call(binary, "edit", "outside", "extra/package.json", "--stdin",
         data='{"name":"outside","version":"1.0.0"}')
    error = call(binary, "prepare-pnpm", "outside", "--filter", "client",
                 "--filter", "outside", success=False)
    assert "unknown workspace package in filter: outside" in error, error
    print("rejected non-member alongside valid filter", flush=True)

    installation = call(binary, "prepare-pnpm", "a", "--filter", "client").strip()
    registry = root / ".vepo/pnpm-runs"
    original = (root / SOURCE).read_text()
    assert '"host"' in original

    def select(name, broken=False):
        text = original.replace('"host"', json.dumps(name))
        if broken:
            text = text.replace('= "a";', '= 0;')
        call(binary, "edit", name, SOURCE, "--stdin", data=text)
        assert call(binary, "read", name, SOURCE) == text

    def run(name, *command, success=True):
        return call(binary, "run", name, "--no-capture", "--installation",
                    installation, "--", *command, success=success)

    # The kernel must reject writable descriptors on protected source before
    # shared mappings can dirty its cached pages. Other paths remain writable.
    call(binary, "run", "a", "--no-capture", "--installation", installation,
         "--readonly", "producer/src", "--", "node", "-e", """
const fs = require("fs");
const assert = require("node:assert/strict");
assert.throws(() => fs.openSync(process.argv[1], "r+"), {code:"EACCES"});
fs.writeFileSync("scratch", "first");
assert.equal(fs.readFileSync("scratch", "utf8"), "first");
const writer = fs.openSync("scratch", "r+");
assert.equal(fs.writeSync(writer, "other", 0), 5);
fs.closeSync(writer);
assert.equal(fs.readFileSync("scratch", "utf8"), "other");
fs.truncateSync("scratch", 2);
const fd = fs.openSync("scratch", "r");
fs.writeFileSync("replacement", "latest");
fs.renameSync("replacement", "scratch");
assert.equal(fs.readFileSync(fd, "utf8"), "ot");
fs.closeSync(fd);
assert.equal(fs.readFileSync("scratch", "utf8"), "latest");
""", SOURCE)

    @contextlib.contextmanager
    def held(name):
        # The marker is written after the build. Keep this mount alive while a
        # second process edits, rebuilds and tests the same logical source path.
        args = dict(delta=name, command=["sh", "-c", BUILD, "worker", name, "hold"],
                    capture=False, installation=installation)
        request = dict(jsonrpc="2.0", id=1, method="tools/call",
                       params=dict(name="vepo_run", arguments=args))
        with subprocess.Popen([binary, "mcp"], cwd=root, env=env, text=True,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as proc:
            try:
                proc.stdin.write(json.dumps(request) + "\n")
                proc.stdin.close()
                proc.stdin = None
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        raise AssertionError(proc.communicate())
                    marker = next(registry.glob("vepo-*/root/.ready"), None)
                    if marker:
                        break
                    time.sleep(.05)
                else:
                    raise TimeoutError("MCP command did not finish its private build")
                try:
                    yield
                finally:
                    (marker.parent / ".release").touch()
                out, err = proc.communicate(timeout=60)
                response = json.loads(out)["result"]
                assert proc.returncode == 0 and not response.get("isError"), (response, err)
                body = json.loads(response["content"][0]["text"])
                assert body["base"] == base and body["installation"] == installation
                assert body["exec"]["exit_code"] == 0, body
                assert body["exec"]["stdout"].count("checked " + name) == 2
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()

    select("b")
    for sibling in ("b", "a"):
        with held(sibling):
            if sibling == "b":
                select("a", broken=True)
                error = run("a", "sh", "-c", BUILD, "worker", "a", "free", success=False)
                assert "TS2322" in error, error
                select("a")
            out = run("a", "sh", "-c", BUILD, "worker", "a", "free")
            assert out.count("checked a") == 2
            assert not (root / "producer/dist").exists()
            assert not (root / "node_modules").exists()
        assert not list(registry.iterdir())
        print("independent builds passed", sibling, "and a", flush=True)

    # Two private writable views share the authenticated dependency index.
    # Leave action caching off so both readers must exercise the mount.
    ids = {json.loads(call(binary, "read", name, SOURCE, "--json"))["delta_id"]: name
           for name in ("a", "b")}
    assert len(ids) == 2
    plan = lab / "plan.json"
    plan.write_text(json.dumps({"steps": [{
        "name": "inspect", "inputs": "FullTree", "cacheable": False,
        "toolchain": {"installation_id": installation},
        "command": ["node", "-e", """
const fs = require("fs");
const assert = require("node:assert/strict");
assert(fs.readdirSync("producer").includes("node_modules"));
assert(fs.readdirSync("producer/node_modules").includes("zod"));
assert(require("./producer/node_modules/zod").z.string().parse("ok") === "ok");
assert.throws(() => fs.writeFileSync("producer/node_modules/leak", "x"));
fs.writeFileSync(".private", fs.readFileSync(process.argv[1]), { flag: "wx" });
fs.writeFileSync(".ready", "");
const wait = new Int32Array(new SharedArrayBuffer(4));
for (let i = 0; i < 300 && !fs.existsSync(".release"); i++) {
    Atomics.wait(wait, 0, 0, 50);
}
assert(fs.existsSync(".release"), "timed out waiting for the other mount");
process.stdout.write(fs.readFileSync(".private"));
""", SOURCE],
    }]}))
    # Each worker waits after writing the same path. Require both views to
    # expose their own bytes before allowing either worker to finish.
    mounts = root / ".vepo/compute/mounts"
    command = [binary, "compute", "batch", *ids, "--plan", plan,
               "--virtual", "--jobs", "2", "--jsonl"]
    with subprocess.Popen(command, cwd=root, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        try:
            deadline = time.monotonic() + 45
            while proc.poll() is None and time.monotonic() < deadline:
                views = [p.parent for p in mounts.glob("vepo-*/root/.ready")]
                if len(views) == 2:
                    assert {(view / ".private").read_text() for view in views} == {
                        original.replace('"host"', json.dumps(name)) for name in ids.values()
                    }
                    for view in views:
                        (view / ".release").touch()
                    break
                time.sleep(.05)
            else:
                stream, err = proc.communicate(timeout=10)
                raise AssertionError(("two private compute mounts were never ready together",
                                      stream, err))
            stream, err = proc.communicate(timeout=60)
            assert proc.returncode == 0, (stream, err)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    left, right, end = map(json.loads, stream.splitlines())
    assert end["type"] == "complete"
    batch = end["batch"]
    assert batch["failed_count"] == 0 and batch["executed_count"] == 2, batch
    assert {left["label"], right["label"]} == set(batch["reports"]) == set(ids)
    for event in (left, right):
        key, report = event["label"], event["report"]
        assert event["type"] == "step" and batch["reports"][key] == [report]
        assert report["delta_id"] == key and report["exit_code"] == 0
        assert report["stdout"] == original.replace('"host"', json.dumps(ids[key]))
    assert not list(mounts.iterdir())
    print("concurrent compute readers and private writes passed", flush=True)

    # Pin a private copy, then change both backing files between calls on the
    # same server. Compare the complete sandbox-visible bytes to a normal run.
    copies = lab / "pin-tools"
    copies.mkdir()
    for name in ("node", "pnpm"):
        shutil.copy2(tools / name, copies / name)
    fresh = dict(env, VEPO_PNPM_TOOLS=str(copies))
    pinned = dict(fresh, VEPO_PIN_PNPM_TOOLS="1")
    probe = ["sh", "-ec", """
test ! -e .private
touch .private
test "$(node -p process.execPath)" = /tools/node
test ! -w /tools/node
test ! -w /tools/pnpm
node --version
pnpm --version
sha256sum /tools/node /tools/pnpm
"""]
    control = run("a", *probe)
    head = json.loads(call(binary, "read", "a", SOURCE, "--json"))["delta_id"]
    args = dict(delta=head, command=probe, capture=False, installation=installation)
    attempts = set()
    with subprocess.Popen([binary, "mcp"], cwd=root, env=pinned, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        try:
            for seq in (1, 2):
                request = dict(jsonrpc="2.0", id=seq, method="tools/call",
                               params=dict(name="vepo_run", arguments=args))
                proc.stdin.write(json.dumps(request) + "\n")
                proc.stdin.flush()
                if not select_io.select([proc.stdout], [], [], 90)[0]:
                    raise TimeoutError("pinned MCP run did not finish")
                reply = json.loads(proc.stdout.readline())
                assert reply["id"] == seq and not reply["result"].get("isError"), reply
                body = reply["result"]["structuredContent"]
                assert body["delta_id"] == head and body["installation"] == installation
                assert body["exec"]["exit_code"] == 0 and body["exec"]["stdout"] == control, body
                assert body["receipt"]["tools_pinned"] and body["receipt"]["retired"]
                assert not list(registry.iterdir())
                attempts.add(body["receipt"]["attempt"])
                if seq == 1:
                    for path in copies.iterdir():
                        stat = path.stat()
                        with path.open("r+b") as tool:
                            tool.seek(-1, os.SEEK_END)
                            byte = tool.read(1)[0]
                            tool.seek(-1, os.SEEK_END)
                            tool.write(bytes([byte ^ 1]))
                        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
                        assert path.stat().st_size == stat.st_size
                        assert path.stat().st_mtime_ns == stat.st_mtime_ns
            proc.stdin.close()
            assert proc.wait(timeout=15) == 0
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    assert len(attempts) == 2
    for environment in (fresh, pinned):
        refused = subprocess.run([binary, "run", head, "--no-capture", "--installation",
                                  installation, "--", "echo", "UNEXPECTED_CHILD"],
                                 cwd=root, env=environment, text=True, capture_output=True, timeout=60)
        assert refused.returncode and "node or pnpm changed" in refused.stderr, refused
        assert "UNEXPECTED_CHILD" not in refused.stdout and not list(registry.iterdir())
    print("pinned tool bytes survived mutation, fresh processes rejected changed tools", flush=True)

    # Cache a successful negative lookup. A producer that discovers a
    # previously absent external input must subsequently track its changes.
    script = "sdk/scripts/build.mjs"
    producer = """
import * as fs from 'node:fs';
fs.mkdirSync('sdk/dist');
const path = 'optional/value';
const value = fs.existsSync(path) ? fs.readFileSync(path, 'utf8') : 'absent';
fs.writeFileSync('sdk/dist/value', value);
if (value === 'broken') process.exit(17);
"""
    call(binary, "fork", "a", "sdk")
    call(binary, "edit", "sdk", script, "--stdin", data=producer)

    def sdk(name, expected, reuse):
        head = json.loads(call(binary, "read", name, script, "--json"))["delta_id"]
        clean = run(head, "sh", "-ec", "node sdk/scripts/build.mjs; cat sdk/dist/value")
        assert clean == expected, clean
        result = call(binary, "run", name, "--no-capture", "--installation",
                      installation, "--sdk-build", "--", "sh", "-ec",
                      "cat sdk/dist/value; ! touch sdk/dist/leak", receipt=True)
        assert result.startswith(clean), result
        fields = dict(item.split("=", 1) for item in result.splitlines()[-1].split() if "=" in item)
        assert fields["delta"] == head and fields["reuse"] == reuse, result
        return fields["producer"], fields["build"]

    shared = sdk("sdk", "absent", "false")
    # Reuse the CLI producer through the two other virtual entry points.
    # Each call must execute the selected source on a fresh private mount.
    def mcp(name, arguments):
        request = dict(jsonrpc="2.0", id=1, method="tools/call",
                       params=dict(name=name, arguments=arguments))
        reply = json.loads(call(binary, "mcp", data=json.dumps(request) + "\n"))["result"]
        assert not reply.get("isError"), reply
        return reply["structuredContent"]

    head = json.loads(call(binary, "read", "sdk", script, "--json"))["delta_id"]
    command = ["sh", "-ec", "cat sdk/dist/value; ! touch sdk/dist/leak"]
    options = dict(installation=installation, sdk_build=True)
    diagnostic = mcp("vepo_run", dict(**options, delta=head, command=command, capture=False))
    job = dict(**options, key="sdk", inputs=[head], argv=command)
    live = mcp("vepo_live", dict(snapshot=dict(generation=1, checks=[job])))
    assert live["passed"], live
    finished, = (e for e in live["events"] if e["event"] == "finished")
    assert not finished["stale"] and finished["integrated"] == head
    attempts = set()
    for result in (diagnostic, finished["diagnostic"]):
        assert result["delta_id"] == head and result["installation"] == installation
        assert result["exec"]["stdout"] == "absent" and result["exec"]["exit_code"] == 0
        receipt = result["receipt"]
        assert receipt["retired"] and receipt["build_reused"]
        artifact = receipt["artifact"]
        assert (artifact["producer"], artifact["digest"]) == shared
        attempts.add(receipt["attempt"])
    assert len(attempts) == 2 and not list(registry.iterdir())
    print("CLI, MCP and live consumed the same SDK", flush=True)
    call(binary, "fork", "sdk", "consumer")
    call(binary, "edit", "consumer", "client/src/new.ts", "--stdin", data="export {}")
    assert sdk("consumer", "absent", "true") == shared
    call(binary, "edit", "consumer", "optional/value", "--stdin", data="added")
    assert sdk("consumer", "added", "false")[1] != shared[1]
    call(binary, "edit", "consumer", "optional/value", "--stdin", data="broken")
    for _ in range(2):
        error = call(binary, "run", "consumer", "--no-capture", "--installation",
                     installation, "--sdk-build", "--", "echo", "UNEXPECTED_CHILD", success=False)
        assert "exit=17" in error and "UNEXPECTED_CHILD" not in error, error
    call(binary, "edit", "consumer", "optional/value", "--stdin", data="fixed")
    sdk("consumer", "fixed", "false")

    # Listing the root must invalidate on creation even without a lookup.
    listing = producer.replace("fs.existsSync(path) ? fs.readFileSync(path, 'utf8')",
                               "fs.readdirSync('.').includes('discovered') ? 'listed'")
    call(binary, "edit", "sdk", script, "--stdin", data=listing)
    sdk("sdk", "absent", "false")
    call(binary, "edit", "sdk", "discovered", "--stdin", data="new")
    sdk("sdk", "listed", "false")
    # A host policy change need not move any Delta. A clean build would
    # now fail at mkdir, so the cached success must not bypass that policy.
    policy = root / "vepo.toml"
    assert not policy.exists()
    policy.write_text('readonly_paths = ["sdk/dist"]\n')
    try:
        clean_error = run("sdk", "node", script, success=False)
        assert "EACCES" in clean_error, clean_error
        error = call(binary, "run", "sdk", "--no-capture", "--installation",
                     installation, "--sdk-build", "--", "echo", "UNEXPECTED_CHILD", success=False)
        assert "EACCES" in error and "UNEXPECTED_CHILD" not in error, error
    finally:
        policy.unlink()
    print("SDK reuse, failed build and new input checks passed", flush=True)

    config = "pnpm-workspace.yaml"
    call(binary, "edit", "a", config, "--stdin",
         data=(root / config).read_text() + "overrides:\n  zod: 4.6.7\n")
    message = run("a", "echo", "UNEXPECTED_CHILD", success=False)
    assert "installation input changed" in message and "UNEXPECTED_CHILD" not in message
    assert (root / SOURCE).read_text() == original
    for name in ("a", "b"):
        assert call(binary, "read", name, SOURCE) == original.replace('"host"', json.dumps(name))
    call("git", "diff", "--exit-code")
    assert not list(registry.iterdir())
    print("PASS frozen pnpm virtual execution")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or sys.platform != "linux":
        raise SystemExit("Use python3 check.py /path/to/vepo on Linux with assertions enabled")
    directory = Path(tempfile.mkdtemp(prefix="vepo-pnpm-test-"))
    try:
        check(Path(sys.argv[1]).resolve(strict=True),
              Path(os.environ["VEPO_PNPM_TOOLS"]).resolve(strict=True), directory)
    finally:
        # Never recursively clean through a live or abandoned mount.
        for registry in ("pnpm-runs", "compute/mounts"):
            attempts = directory / "repo/.vepo" / registry
            if attempts.exists() and any(attempts.iterdir()):
                raise RuntimeError(f"unretired attempt, preserved {directory}")
        shutil.rmtree(directory)

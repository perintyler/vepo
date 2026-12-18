"""Disposable Linux integration gate. Retain stdout (including all events) as evidence."""
import json
import os
from pathlib import Path
import runpy
import shutil
import signal
import subprocess
import sys
import tempfile
import time

# Reuse the actual build, runtime resolution, declaration resolution and Vitest checks.
fixture = runpy.run_path(str(Path(__file__).with_name("check.py")))
SDK = fixture["SOURCE"]
CLIENT = "client/src/consumer.test.ts"
# Keep argv identical across CLI updates. Only the immutable source IDs change.
STREAM_BUILD = """set -eu
if grep -Fq 'revision: "v1"' producer/src/logging/index.ts; then
    set -- v1 hold
else
    set -- v2 free
fi
""" + fixture["BUILD"]
SDK_BUILD = """set -eu
test ! -e producer/dist
test ! -e .private
pnpm --dir producer run build
cd client
node check.mjs "$1"
"""
OTHER = """set -eu
test "$(cat c.txt)" = independent
test ! -e producer/dist
test ! -e node_modules
test ! -e .private
echo independent >.private
touch .other
while test ! -e .release; do sleep .05; done
test ! -e producer/dist
test "$(cat .private)" = independent
echo independent
"""


def check(binary, tools, lab):
    root = lab / "repo"
    registry = root / ".vepo/pnpm-runs"
    shutil.copytree(Path(__file__).with_name("fixture"), root)
    env = dict(HOME=str(lab), PATH="/usr/bin:/bin", VEPO_PNPM_TOOLS=str(tools),
               GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="fixture", GIT_COMMITTER_NAME="fixture",
               GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_EMAIL="fixture@example.invalid")

    def call(*args, data=None, fail=False):
        result = subprocess.run(args, cwd=root, env=env, text=True, input=data,
                                stdout=subprocess.PIPE, timeout=150)
        assert (result.returncode > 0 if fail else result.returncode == 0), (args, result.stdout)
        return result.stdout

    call("git", "init", "-q", "-b", "main")
    call("git", "add", ".")
    call("git", "commit", "-qm", "fixture")
    base = call("git", "rev-parse", "HEAD").strip()
    call(binary, "init")
    sources = {}

    def save(name, path, text):
        call(binary, "new", name)
        call(binary, "edit", name, path, "--stdin", data=text)
        row = json.loads(call(binary, "read", name, path, "--json"))
        assert row["content"] == text
        sources[row["delta_id"]] = (path, text)
        return row["delta_id"]

    def producer(version):
        return save("sdk-" + version, SDK, (root / SDK).read_text().replace('"host"', json.dumps(version)))

    def consumer(version):
        assertion = f'expect(revision, "consumer requires {version}").toBe("{version}")'
        text = (root / CLIENT).read_text().replace('expect(revision).toBe(process.env.EXPECTED)', assertion)
        return save("client-" + version, CLIENT, text)

    a1, b1 = producer("v1"), consumer("v1")
    installation = call(binary, "prepare-pnpm", a1, "--filter", "client").strip()

    def build(a, b):
        return dict(key="client", inputs=[a, b], installation=installation,
                    argv=["sh", "-c", STREAM_BUILD])

    def sdk(a, version):
        return dict(key="sdk", inputs=[a], installation=installation,
                    argv=["sh", "-c", SDK_BUILD, "worker", version])

    attempts = set()

    def verify(event, job, generation, stale=False, broken=False):
        assert event["event"] == ("failed" if broken else "finished"), event
        assert event["key"] == job["key"] and event["inputs"] == job["inputs"]
        assert event["generation"] == generation and event["stale"] is stale
        assert event["started_generation"] == (1 if job["key"] == "other" else generation)
        diag = event["diagnostic"]
        assert diag["delta_id"] == event["integrated"] and diag["base"] == base
        receipt = diag["receipt"]
        assert receipt["installation"] == diag["installation"] == job.get("installation")
        assert receipt["retired"] and receipt["attempt"] not in attempts
        attempts.add(receipt["attempt"])
        assert receipt["exit_code"] == diag["exec"]["exit_code"] == (1 if broken else 0)
        for oid in job["inputs"]:
            path, text = sources[oid]
            assert call(binary, "read", event["integrated"], path) == text
        out = diag["exec"]["stdout"]
        if job["key"] == "other":
            assert out.strip() == "independent"
        elif broken:
            assert "checked v2" in out and "consumer requires v1" in out
        else:
            version = "v1" if job["inputs"][0] == a1 else "v2"
            assert out.count("checked " + version) == (1 if job["key"] == "sdk" else 2)

    # Establish the compatible baseline via the finite MCP surface.
    initial = dict(build(a1, b1), argv=["sh", "-c", fixture["BUILD"], "worker", "v1", "free"])
    args = dict(snapshot=dict(generation=1, checks=[initial]))
    request = dict(jsonrpc="2.0", id=1, method="tools/call",
                   params=dict(name="vepo_live", arguments=args))
    raw = call(binary, "mcp", data=json.dumps(request) + "\n")
    print(raw, flush=True)
    body = json.loads(json.loads(raw)["result"]["content"][0]["text"])
    assert body["passed"] and body["events"][-1]["success"]
    verify(next(e for e in body["events"] if e["event"] == "finished"), initial, 1)

    held = build(a1, b1)
    other = dict(key="other", inputs=[save("other", "c.txt", "independent\n")],
                 argv=["sh", "-c", OTHER])
    with subprocess.Popen([binary, "live", "--jobs", "4"], cwd=root, env=env, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def send(generation, *jobs):
            proc.stdin.write(json.dumps(dict(generation=generation, checks=[*jobs, other])) + "\n")
            proc.stdin.flush()

        events = []

        def receive():
            line = proc.stdout.readline()
            print(line, end="", flush=True)
            event = json.loads(line)
            events.append(event)
            return event

        def completion():
            while True:
                event = receive()
                if event["event"] not in ("accepted", "started", "superseded"):
                    return event

        def ready(name):
            while proc.poll() is None:
                marker = next(registry.glob("vepo-*/root/" + name), None)
                if marker:
                    return marker.parent
                time.sleep(.05)
            raise AssertionError(proc.stdout.read())

        try:
            signal.alarm(240)
            first = sdk(a1, "v1")
            send(1, held, first)
            verify(completion(), first, 1)
            old, independent = ready(".ready"), ready(".other")
            assert old != independent
            a2 = producer("v2")
            broken, second = build(a2, b1), sdk(a2, "v2")
            send(2, broken, second)
            results = {e["key"]: e for e in (completion(), completion())}
            verify(results["sdk"], second, 2)
            verify(results["client"], broken, 2, broken=True)
            repaired = build(a2, consumer("v2"))
            send(3, repaired)
            verify(completion(), repaired, 3)
            # A delayed successful completion cannot stand in for the repaired client.
            (old / ".release").touch()
            verify(completion(), held, 1, stale=True)
            (independent / ".release").touch()
            proc.stdin.close()
            verify(completion(), other, 3)
            summary = receive()
            assert summary["event"] == "summary" and summary["success"] and summary["generation"] == 3
            assert [e["generation"] for e in events if e["event"] == "accepted"] == [1, 2, 3]
            starts = [(e["generation"], e["key"]) for e in events if e["event"] == "started"]
            assert sorted(starts) == [(1, "client"), (1, "other"), (1, "sdk"),
                                      (2, "client"), (2, "sdk"), (3, "client")]
            assert [e["inputs"] for e in events if e["event"] == "superseded"] == [[a1, b1]]
            assert proc.wait(timeout=15) == 0 and not proc.stdout.read()
        finally:
            signal.alarm(0)
            if proc.poll() is None:
                proc.send_signal(signal.SIGINT)
                try:
                    proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    proc.kill()

    config = "pnpm-workspace.yaml"
    changed = save("changed", config, (root / config).read_text() + "overrides:\n  zod: 4.6.7\n")
    invalid = dict(key="wrong", inputs=[changed], installation=installation, argv=["echo", "UNEXPECTED"])
    raw = call(binary, "live", data=json.dumps(dict(generation=1, checks=[invalid])) + "\n", fail=True)
    print(raw, flush=True)
    failed = next(e for e in map(json.loads, raw.splitlines()) if e["event"] == "failed")
    assert failed["inputs"] == [changed] and not failed.get("diagnostic")
    assert "installation input changed" in failed["error"] and "UNEXPECTED" not in raw
    assert not list(registry.iterdir())
    for path in ("producer/dist", "node_modules", ".private", ".ready", ".other", ".release", "c.txt"):
        assert not (root / path).exists(), path
    call("git", "diff", "--exit-code", "HEAD")
    print("PASS live frozen pnpm with independent source task")


def timeout(*_):
    raise TimeoutError("live commands did not drain")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or sys.platform != "linux":
        raise SystemExit("Use python3 -IB live.py /path/to/vepo on Linux with assertions enabled")
    signal.signal(signal.SIGALRM, timeout)
    directory = Path(tempfile.mkdtemp(prefix="vepo-live-"))
    try:
        check(Path(sys.argv[1]).resolve(strict=True),
              Path(os.environ["VEPO_PNPM_TOOLS"]).resolve(strict=True), directory)
    except BaseException:
        print(f"preserved fixture {directory}", file=sys.stderr)
        raise
    else:
        shutil.rmtree(directory)

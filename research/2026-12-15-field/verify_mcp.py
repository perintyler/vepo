import json
import os
import pathlib
import subprocess
import sys
import tempfile

p = pathlib.Path(__file__).parent.resolve()
py = sys.executable
bin = sys.argv[1]
env = {"PATH": os.environ["PATH"], "VEPO_EVENTS": "off", "GIT_CONFIG_NOSYSTEM": "1"}
with tempfile.TemporaryDirectory() as td:
    root = pathlib.Path(td).resolve()
    repo = root / "repo"
    repo.mkdir()
    env.update(
        HOME=str(root),
        TMPDIR=str(root),
        VEPO_SKELETON_DIR=str(root / "slots"),
        VEPO_CACHE_DIR=str(root / "cache"),
        VEPO_INDEX_DIR=str(root / "index"),
    )

    def exe(*args, data=None, fail=False):
        p = subprocess.run(
            args,
            cwd=repo,
            env=env,
            input=data,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if bool(p.returncode) != fail:
            print(p.returncode, args, p.stdout, p.stderr)
            raise RuntimeError(f"command {args} failed")
        return p.stderr if fail else p.stdout

    def cli(*args, **kwargs):
        return exe(bin, *args, **kwargs)

    def refs():
        return {
            d["name"]: d["id"] for d in json.loads(cli("status", "--json"))["deltas"]
        }

    exe("git", "init", "-q")
    (repo / "provider.py").write_text("def value():\n    return 0\n")
    (repo / "user.py").write_text("def default(x):\n    return x or 10\n")
    exe("git", "add", ".")
    exe(
        "git",
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=f@example.invalid",
        "commit",
        "-qm",
        "fixture",
    )
    cli("init")
    for d, path, data in [
        ("A", "provider.py", "def value():\n    return None\n"),
        ("B", "user.py", "def default(x):\n    return 10 if x == 0 else x\n"),
        (
            "T",
            "tests/test_boundary.py",
            "from provider import value\nfrom user import default\ndef test_boundary():\n    assert default(value()) == 10\n",
        ),
        (
            "Warn",
            "tests/test_boundary.py",
            "import warnings\nfrom provider import value\nfrom user import default\ndef test_boundary():\n    warnings.warn('one')\n    warnings.warn('two')\n    assert default(value()) == 10\n",
        ),
        (
            "Teardown",
            "tests/test_boundary.py",
            "import pytest\nfrom provider import value\nfrom user import default\n@pytest.fixture\ndef val():\n    yield value()\n    if default(value()) is None:\n        raise RuntimeError('teardown only on combined')\ndef test_boundary(val):\n    assert default(val) == 10\n",
        ),
        ("Other", "tests/test_other.py", "def test_other():\n    pass\n"),
        ("Clean", "provider.py", "def value():\n    return int('0')\n"),
        ("Fail", "provider.py", "def value():\n    return 2\n"),
    ]:
        cli("new", d)
        cli("edit", d, path, "--stdin", data=data)
    before = refs()
    mcp = subprocess.Popen(
        [bin, "mcp"],
        cwd=repo,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    def send(i, name, args):
        mcp.stdin.write(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {"name": name, "arguments": args},
                }
            )
            + "\n"
        )
        mcp.stdin.flush()

    def read():
        v = json.loads(mcp.stdout.readline())
        assert not v.get("error") and not v["result"].get("isError"), v
        return v["id"], json.loads(v["result"]["content"][0]["text"])

    try:
        cmd = [py, "-m", "pytest", "-v", "tests/test_boundary.py::test_boundary"]
        send(
            1,
            "vepo_interactions",
            {"deltas": ["A", "B"], "test_from": "Warn", "record": True, "command": cmd},
        )
        send(2, "vepo_status", {})
        responses = [read(), read()]
        print("response order", [i for i, v in responses], flush=True)
        assert responses[0][0] == 2
        r = dict(responses)[1]
        print("result", r["outcome"], r["test_id"], r["reason"], flush=True)
        assert r["outcome"] == "interaction" and before == refs()
        logs = {c["log_id"] for rd in r["rounds"] for c in rd["matrix"]}
        assert len(logs) == 8
        for i, log in enumerate(logs):
            send(10 + i, "vepo_logs", {"log_id": log})
            key, detail = read()
            assert "2 warnings" in str(detail), detail
        send(3, "vepo_observations", {"delta": before["A"], "limit": 2})
        i, history = read()
        assert (
            i == 3
            and len(history) == 2
            and all(not x["stale_or_missing_refs"] for x in history)
        )
        assert py not in json.dumps(history)
        send(
            4,
            "vepo_interactions",
            {"deltas": ["A", "B"], "test_from": "Teardown", "command": cmd},
        )
        i, t = read()
        assert i == 4 and t["outcome"] == "unknown"
        send(5, "vepo_observations", {})
        assert len(read()[1]) == 2 and before == refs()
        print(
            "all 8 logs readable, two records, no command or ref changes, teardown unknown"
        )
    finally:
        mcp.stdin.close()
        mcp.wait(timeout=20)

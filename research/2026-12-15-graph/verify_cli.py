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
            check=False,
            cwd=repo,
            env=env,
            input=data,
            text=True,
            capture_output=True,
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

    def read(args, expected):
        r = json.loads(cli(*args))
        print("outcome", r["outcome"], "reason", r["reason"], r["test_id"], flush=True)
        if r["outcome"] != expected:
            print(r)
            for cell in r["rounds"][0]["matrix"]:
                print(
                    (repo / ".vepo/logs" / f"{cell['log_id']}.combined").read_text()[
                        :1300
                    ]
                )
        assert r["outcome"] == expected and before == refs()
        assert len({c["log_id"] for rd in r["rounds"] for c in rd["matrix"]}) == 8
        return r

    def args(a="A", b="B", test="T"):
        return [
            "interactions",
            a,
            b,
            "--test-from",
            test,
            "--record",
            "--json",
            "--",
            py,
            "-m",
            "pytest",
            "-v",
            "tests/test_other.py::test_missing"
            if test == "Other"
            else "tests/test_boundary.py::test_boundary",
        ]

    result = read(args(), "interaction")
    read(result["replay_argv"][1:], "interaction")
    read(args(a="Clean"), "all_passed")
    read(args(a="Fail"), "individual_failure")
    read(args(test="Other"), "unknown")
    read(args(test="Teardown"), "unknown")
    assert "conflict" in cli(*args(b="Fail"), fail=True)
    assert "three distinct" in cli(*args(b="A"), fail=True)
    assert before == refs()

    def history():
        return json.loads(cli("observations", "--json"))

    saved = history()
    assert len(saved) == 10 and all(not r["stale_or_missing_refs"] for r in saved)
    assert len({r["observation"]["attempt"] for r in saved}) == 10
    assert "no recognized test edits" in cli(
        "compare",
        "T",
        "--record",
        "--cross-test",
        "--test-from",
        "A",
        "--",
        "true",
        fail=True,
    )
    assert history() == saved
    cli("compare", "A", "--record", "--", "true")
    assert len(history()) == 11 and before == refs()
    cli("edit", "A", "provider.py", "--stdin", data="def value(): return 42\n")
    assert sum("A" in r["stale_or_missing_refs"] for r in history()) == 7
    print(
        "all cases passed, refs unchanged before deliberate edit and old evidence marked stale"
    )

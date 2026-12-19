"""Measure common candidate pairs without consulting any hidden grade."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

S = Path(__file__).resolve().parent
sys.path.insert(0, str(S))
from launch import ORDER
from probes import NAMES


def read(p):
    return json.loads(p.read_text())


def write(p, x):
    p.write_text(json.dumps(x, indent=2) + "\n")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def folder(rep, t, a="V"):
    return (
        S / "focused" / rep / "runs" / t / "V"
        if a == "V"
        else S / "runs" / rep / t / "A"
    )


def parse(p):
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def check_pins():
    for line in (S / "pinned.sha").read_text().splitlines():
        h, name = line.split(maxsplit=1)
        assert sha(Path(name)) == h, name


def prepare(root, t, engine):
    start = time.monotonic()
    src = S / "cases" / t / "public"
    shutil.copytree(src, root, dirs_exist_ok=True)
    shutil.copyfile(S / "trial.py", root / "trial.py")
    h = root / ".trial"
    h.mkdir()
    write(
        h / "settings.json",
        dict(
            target="more_itertools/more.py",
            engine=engine,
            origin=time.time(),
            cli=str(S / "bin/vepo"),
        ),
    )

    def trial(*args):
        return subprocess.run(
            [sys.executable, "-IB", "trial.py", *args],
            cwd=root,
            check=True,
            timeout=40,
            capture_output=True,
            text=True,
        )

    trial("--setup")
    return trial, h, time.monotonic() - start


def measure(rep, t):
    d = folder(rep, t)
    result = read(d / "result.json")
    out = S / "matrix" / rep / t
    out.mkdir(exist_ok=True, parents=True)
    probes = S / "probes.py"
    check = out / "receipt.json"
    if check.exists():
        return
    tr = result["trials"]
    assert tr == parse(d / "executions.jsonl")
    files = [d / r["file"] for r in tr]
    assert all(sha(p) == r["sha"] for p, r in zip(files, tr))
    record = dict(
        rep=rep,
        task=t,
        reference=sha(S / "cases" / t / "public/more_itertools/more.py"),
        probe_code=sha(probes),
        proposals=[r["sha"] for r in tr],
        public_passes=[i for i, r in enumerate(tr) if r["verdict"] == "pass"],
        checks={},
        git_s=0,
        probe_s=0,
    )
    if not tr:
        write(check, record)
        return
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        trial, h, setup = prepare(root, t, "plain")
        start = time.monotonic()
        trial(*files)
        elapsed = time.monotonic() - start
        plain = parse(h / "executions.jsonl")
        write(out / "sequential.json", plain)
        assert [(x["sha"], x["verdict"]) for x in plain] == [
            (x["sha"], x["verdict"]) for x in tr
        ], (rep, t, plain, tr)
        record.update(git_s=elapsed, git_setup=setup)
    if record["public_passes"]:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            trial, h, setup = prepare(root, t, "vepo")
            record["probe_setup"] = setup
            env = {
                k: v
                for k, v in os.environ.items()
                if not k.startswith(("GIT_", "VEPO_"))
            }
            env.update(
                VEPO_DATA_DIR=str(h / "data"),
                VEPO_SKELETON_DIR=str(h / "pool"),
                VEPO_TRACE_LOG=str(h / "trace.jsonl"),
            )

            def vepo(*args):
                return subprocess.check_output(
                    [S / "bin/vepo", *args], env=env, cwd=root, text=True, timeout=40
                )

            start = time.monotonic()
            names = []
            for i in record["public_passes"]:
                name = "option" + str(i)
                names.append(name)
                vepo("new", name)
                vepo("edit", name, "more_itertools/more.py", "--file", files[i])
                assert (
                    json.loads(vepo("read", name, "more_itertools/more.py", "--json"))[
                        "content"
                    ].encode()
                    == files[i].read_bytes()
                )
            masks = [0] + [1 << k for k in range(len(names))]
            raw = vepo(
                "experiment",
                *names,
                "--jobs",
                "2",
                "--masks",
                ",".join(map(str, masks)),
                "--",
                sys.executable,
                "-IB",
                probes,
                t,
            )
            record["probe_s"] = time.monotonic() - start
            report = json.loads(raw)
            assert [r["mask"] for r in report["rows"]] == masks and report["planner"][
                "executed"
            ] == len(masks)
            write(out / "experiment.json", report)
            shutil.copyfile(h / "trace.jsonl", out / "trace.jsonl")

            def decode(r):
                v = r["check"]
                if v["outcome"] != "pass":
                    return {n: None for n in NAMES}
                obs = json.loads(v["stdout"])
                assert set(obs) == set(NAMES)
                return obs

            base = decode(report["rows"][0])
            assert all(base.values())
            for i, r in zip(record["public_passes"], report["rows"][1:]):
                obs = decode(r)
                record["checks"][str(i)] = {
                    n: None if obs[n] is None else obs[n] == base[n] for n in NAMES
                }
    write(check, record)
    print(
        rep,
        t,
        len(files),
        record["public_passes"],
        [sum(v == False for v in x.values()) for x in record["checks"].values()],
        flush=True,
    )


if __name__ == "__main__":
    check_pins()
    for rep in ["1", "2"]:
        for t in ORDER:
            if (folder(rep, t) / "result.json").exists():
                measure(rep, t)

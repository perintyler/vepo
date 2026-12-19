import concurrent.futures as cf
import json
import sys

import setup as s
from reduce import hunt, oracle, reduce, test
from setup import base, call, clock, lab, save


def discover(label, inputs, cmd):
    t = clock()
    result = json.loads(
        call(
            label + "-discovery",
            "experiment",
            *inputs,
            "--jobs",
            "2",
            "--budget",
            str(1 << len(inputs)),
            "--",
            *cmd,
        ).stdout
    )
    elapsed = clock() - t
    save(s.out / (label + "-experiment.json"), result)
    obs = {r["mask"]: [r["check"]["outcome"]] for r in result["rows"]}
    n = len(inputs)
    proof = reduce(n, obs)
    assert proof["certified"] == oracle(n, obs)
    for r in result["rows"]:
        if r["check"].get("log_id") and r["check"]["outcome"] == "fail":
            call("evidence", "logs", r["check"]["log_id"], "--json")
            break
    return dict(
        seconds=elapsed,
        proof=proof,
        linear=hunt(n, obs, n + 2, True),
        guided=hunt(n, obs, n + 2),
    )


def race(label, ids, cmd, expected, schedule=(1, 2, 2, 1)):
    results = []
    for iteration, jobs in enumerate(schedule):
        start = clock()

        def worker(item):
            name, d = item
            queue = clock() - start

            def run(mode):
                t = clock()
                p = call(
                    label + "-" + mode,
                    "run",
                    "--no-capture",
                    d,
                    "--",
                    *cmd,
                    mode,
                    strict=False,
                    meta=dict(
                        candidate=name, iteration=iteration, jobs=jobs, queue=queue
                    ),
                )
                tests = [
                    x.split()[1]
                    for x in p.stdout.splitlines()
                    if x.startswith("test ") and x.endswith(" ... ok")
                ]
                status = (
                    "pass"
                    if p.returncode == 0
                    and set(tests)
                    == set(expected[:1] if mode == "screen" else expected)
                    else "fail"
                    if p.returncode == 1 and "LAB_ASSERT" in p.stdout
                    else "unknown"
                )
                return dict(status=status, tests=tests, seconds=clock() - t)

            screen = run("screen")
            held = run("full") if screen["status"] == "pass" else None
            replay = run("replay") if held and held["status"] == "pass" else None
            return dict(
                candidate=name,
                id=d,
                queue=queue,
                screen=screen,
                held=held,
                replay=replay,
                verified=bool(replay and replay["status"] == "pass"),
                finish=clock() - start,
            )

        with cf.ThreadPoolExecutor(jobs) as pool:
            rows = list(pool.map(worker, ids.items()))
        results.append(
            dict(
                jobs=jobs,
                iteration=iteration,
                wall=clock() - start,
                first=min((r["finish"] for r in rows if r["verified"]), default=None),
                rows=rows,
            )
        )
        save(s.out / (label + "-race.json"), results)
        print(
            label,
            jobs,
            results[-1]["first"],
            [r["candidate"] for r in rows if r["verified"]],
            flush=True,
        )
    return results


def real():
    ids = json.loads((s.out / "ids.json").read_text())["ids"]
    cmd = ["python3", "-IB", str(lab / "probe.py")]
    info = discover("real", [ids["noise"], ids["bug"]], cmd + ["screen"])
    print(info, flush=True)
    save(s.out / "real-root.json", info)
    assert info["proof"]["certified"] == [2]
    results = race(
        "real",
        {k: ids[k] for k in ("drop", "exit", "guard", "restore")},
        cmd,
        ["diagnostic", "held"],
    )
    assert all(
        [r["candidate"] for r in a["rows"] if r["verified"]] == ["guard", "restore"]
        for a in results
    )
    call(
        "compare",
        "compare",
        ids["drop"],
        ids["guard"],
        "--json",
        "--",
        *cmd,
        "full",
        strict=False,
    )
    call("verify", "verify", ids["guard"], "--json", "--", *cmd, "full", strict=False)
    p = call(
        "review",
        "review",
        ids["bug"],
        "--base",
        base,
        "--repair",
        ids["guard"],
        "--repair",
        ids["drop"],
        "--expect-test",
        "diagnostic",
        "--expect-test",
        "held",
        "--replay-clean",
        "--json",
        "--",
        *cmd,
        "full",
        strict=False,
    )
    print("review", p.returncode, p.stderr[-200:], p.stdout[:180], flush=True)


if __name__ == "__main__":
    s.init(lab / "runs" / sys.argv[1])
    save(s.out / "validation.json", test())
    real()

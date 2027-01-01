#!/usr/bin/env python3
"""Run one pinned comparison or rebuild its analysis from JSONL."""

import argparse
import json
import os
import random
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import agents
import snapshot

HERE = Path(__file__).resolve().parent
ARMS = "ABC"
FOCUS = (
    "behavioral correctness",
    "concurrency and determinism",
    "compatibility",
    "failure handling",
)
def write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


class Journal:
    def __init__(self, root):
        self.path = root / "events.jsonl"
        self.start = time.monotonic()
        self.lock = threading.Lock()
        self.seq = 0

    def __call__(self, event, **data):
        with self.lock:
            self.seq += 1
            row = dict(
                seq=self.seq,
                seconds=round(time.monotonic() - self.start, 3),
                event=event,
                **data,
            )
            with self.path.open("a") as f:
                print(json.dumps(row, allow_nan=False), file=f, flush=True)
            print(f"{row['seconds']:7.2f} {event} {data.get('worker', '')}", flush=True)


def analyze(root):
    plan = json.loads((root / "manifest.json").read_text())
    events = [
        json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()
    ]
    if [r["seq"] for r in events] != list(range(1, len(events) + 1)):
        raise ValueError("out-of-order or missing events")
    if not plan["workers"] or len(set(plan["workers"])) != len(plan["workers"]):
        raise ValueError("empty or duplicate worker plan")
    if len({sum(w.startswith(arm) for w in plan["workers"]) for arm in ARMS}) != 1:
        raise ValueError("unbalanced arm sizes")
    done = {r["worker"]: r for r in events if r["event"] == "worker_finished"}
    if len(done) != sum(e["event"] == "worker_finished" for e in events):
        raise ValueError("duplicate worker result")
    stats = {}
    claims = []
    experiments = []
    for arm in ARMS:
        workers = [x for x in plan["workers"] if x.startswith(arm)]
        valid = [done[w] for w in workers if w in done and done[w]["status"] == "ok"]
        usage = [
            e["usage"]
            for e in events
            if e["event"] == "usage" and e["worker"] in workers
        ]
        rows = []
        for r in valid:
            for experiment in r["result"]["experiments"]:
                experiments.append(dict(worker=r["worker"], arm=arm, **experiment))
            for i, f in enumerate(r["result"]["findings"]):
                cid = f"{r['worker']}-{i}"
                j = done.get("judge-" + cid, {})
                evidence = j.get("result", {})
                rows.append(
                    dict(
                        id=cid,
                        arm=arm,
                        finding=f,
                        verdict=evidence.get("verdict", "unjudged"),
                        adjudication=evidence,
                        submitted_s=r["elapsed"],
                        adjudicated_at_s=j.get("seconds"),
                    )
                )
        claims.extend(rows)
        confirmed = [x for x in rows if x["verdict"] == "confirmed"]
        disproven = sum(x["verdict"] == "disproven" for x in rows)
        judged = len(confirmed) + disproven
        stats[arm] = dict(
            workers=len(workers),
            completed=len(valid),
            observed_vepo_calls=sum(
                len(e["calls"])
                for e in events
                if e["event"] == "tool_log" and e["worker"] in workers
            ),
            hypotheses=sum(len(x["result"]["hypotheses"]) for x in valid),
            experiments=sum(len(x["result"]["experiments"]) for x in valid),
            claims=len(rows),
            confirmed_claims=len(confirmed),
            unique_confirmed=len({x["adjudication"]["key"] for x in confirmed}),
            disproven=disproven,
            inconclusive=sum(x["verdict"] == "inconclusive" for x in rows),
            unjudged=sum(x["verdict"] == "unjudged" for x in rows),
            precision=round(len(confirmed) / judged, 4) if judged else None,
            judge_reported_repairs=len(
                {
                    x["adjudication"]["key"]
                    for x in confirmed
                    if x["adjudication"]["repair_verified"]
                }
            ),
            first_confirmation_s=min(
                (x["adjudicated_at_s"] for x in confirmed), default=None
            ),
            first_confirmed_submission_s=min(
                (x["submitted_s"] for x in confirmed), default=None
            ),
            worker_seconds=round(
                sum(done[w].get("elapsed", 0) for w in workers if w in done), 3
            ),
            tokens={
                k: sum(u.get(k, 0) for u in usage)
                for k in ("input_tokens", "cached_input_tokens", "output_tokens")
            }
            if usage
            else None,
        )
    complete = bool(events and events[-1]["event"] == "round_finished") and all(
        s["workers"] == s["completed"] and not s["unjudged"] for s in stats.values()
    )
    summary = {
        "schema": 1,
        "mode": plan["mode"],
        "pins": plan["pins"],
        "complete": complete,
        "arms": stats,
        "review_seconds": plan.get("seconds"),
        "wall_seconds": events[-1]["seconds"] if events else None,
        "missing_workers": sorted(set(plan["workers"]) - set(done)),
        "worker_errors": {
            k: v["status"] for k, v in done.items() if v["status"] != "ok"
        },
    }
    write(root / "summary.json", summary)
    (root / "experiments.jsonl").write_text(
        "".join(json.dumps(x) + "\n" for x in experiments)
    )
    (root / "findings.jsonl").write_text("".join(json.dumps(x) + "\n" for x in claims))
    print(json.dumps(summary, indent=2))
    return complete


def run(a):
    if a.mode == "pilot":
        if not all((a.source, a.base, a.head, a.binary, a.sha256)):
            raise ValueError("pilot requires --source --base --head --binary --sha256")
        a.command = [sys.executable, "-IB", str(HERE / "pilot.py")]
        a.workers = 1
    if a.mode == "codex" and (not a.model or not shutil.which("codex")):
        raise ValueError("provide --model and install codex")
    if a.mode == "external" and (
        not a.command
        or not isinstance(a.command, list)
        or not all(isinstance(x, str) for x in a.command)
        or not Path(a.command[0]).is_absolute()
    ):
        raise ValueError(
            "provide --command as a JSON argv array with absolute executable"
        )
    if not all((a.source, a.base, a.head, a.binary, a.sha256)):
        raise ValueError("provide --source --base --head --binary --sha256")
    if not (
        1 <= a.workers <= 12
        and 1 <= a.seconds <= 3600
        and 1 <= a.limit <= 10
        and 1 <= a.judges <= 12
    ):
        raise ValueError("budget out of range")
    binary = a.binary.expanduser().resolve(strict=True)
    if snapshot.digest(binary) != a.sha256:
        raise ValueError("Vepo SHA-256 mismatch")
    root = (
        a.out.expanduser().resolve()
        if a.out
        else HERE
        / "runs"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + secrets.token_hex(3))
    )
    root.mkdir(parents=True, exist_ok=False)
    print(root, flush=True)
    journal = Journal(root)
    with tempfile.TemporaryDirectory(prefix="vrx-") as tmp:
        seed = Path(tmp) / "seed"
        pins = snapshot.prepare(a.source.expanduser().resolve(), a.base, a.head, seed)
        shutil.copyfile(seed / "change.diff", root / "change.diff")
        workers = [f"{arm}{n + 1}" for n in range(a.workers) for arm in ARMS]
        random.Random(a.seed).shuffle(workers)
        settings = dict(
            mode=a.mode, command=a.command, model=a.model, codex=shutil.which("codex")
        )
        plan = dict(
            schema=1,
            started=datetime.now(UTC).isoformat(),
            pins=pins,
            workers=workers,
            focus={w: FOCUS[(int(w[1:]) - 1) % len(FOCUS)] for w in workers},
            seconds=a.seconds,
            limit=a.limit,
            judge_parallelism=a.judges,
            cargo_cache=a.cargo_cache,
            seed=a.seed,
            vepo=str(binary),
            tool=a.sha256,
            host_load=os.getloadavg(),
            python=sys.version,
            code={f.name: snapshot.digest(f) for f in HERE.glob("*.py")},
            **settings,
        )
        write(root / "manifest.json", plan)
        journal("round_started")

        def prepare(w):
            arm = "judge" if w.startswith("judge-") else w[0]
            try:
                repo, e, delta = snapshot.workspace(
                    seed, Path(tempfile.mkdtemp(dir=tmp)), pins, binary, arm
                )
                cargo = snapshot.rust_environment(repo, e, a.cargo_cache)
                journal("worker_prepared", worker=w, delta=delta, cargo=cargo)
                return repo, e, delta
            except Exception as exc:
                journal(
                    "worker_finished",
                    worker=w,
                    status="setup_error",
                    error=str(exc)[:750],
                )

        def work(w, context, finding=None):
            if not context:
                return []
            repo, e, delta = context
            job = dict(base=pins["base"], head=pins["head"], seconds=a.seconds)
            if finding:
                job.update(role="judge", finding=finding)
            else:
                job.update(
                    role="reviewer",
                    arm=w[0],
                    delta=delta,
                    tool=a.sha256,
                    limit=a.limit,
                    focus=plan["focus"][w],
                )
            journal("worker_started", worker=w, job=job)
            start = time.monotonic()
            try:
                result, elapsed = agents.execute(
                    job,
                    repo,
                    e,
                    settings,
                    lambda event, **kw: journal(event, worker=w, **kw),
                )
                calls_file = repo.parent / "home" / "vepo-calls.jsonl"
                calls = (
                    [json.loads(x) for x in calls_file.read_text().splitlines()]
                    if calls_file.exists()
                    else []
                )
                journal("tool_log", worker=w, calls=calls)
                for ref in ("base", "head"):
                    target = "baseline" if ref == "base" else "proposal"
                    if (
                        snapshot.cmd(repo, e, "git", "rev-parse", target)
                        .decode()
                        .strip()
                        != pins[ref]
                    ):
                        raise ValueError("worker moved pinned input")
                if any(not call["allowed"] for call in calls):
                    raise ValueError("disallowed tool request")
                journal(
                    "worker_finished",
                    worker=w,
                    status="ok",
                    elapsed=elapsed,
                    result=result,
                )
                return [
                    (f"judge-{w}-{i}", f)
                    for i, f in enumerate(result.get("findings", []))
                ]
            except Exception as exc:
                journal(
                    "worker_finished",
                    worker=w,
                    status="timeout"
                    if isinstance(exc, subprocess.TimeoutExpired)
                    else "error",
                    error=str(exc)[:750],
                    elapsed=round(time.monotonic() - start, 3),
                )
                return []

        with ThreadPoolExecutor(max_workers=min(4, len(workers))) as pool:
            contexts = list(pool.map(prepare, workers))
        if all(contexts):
            with ThreadPoolExecutor(max_workers=len(workers)) as pool:
                pending = [
                    pair
                    for group in pool.map(work, workers, contexts)
                    for pair in group
                ]
            random.Random(a.seed).shuffle(pending)
            journal("adjudication_started", claims=len(pending))
            with ThreadPoolExecutor(max_workers=a.judges) as pool:
                list(
                    pool.map(
                        lambda pair: work(pair[0], prepare(pair[0]), pair[1]), pending
                    )
                )
        if snapshot.digest(binary) != a.sha256:
            journal("tool_changed")
        else:
            journal("round_finished")
    return analyze(root)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("analyze").add_argument("directory", type=Path)
    q = commands.add_parser("run")
    q.add_argument("--mode", choices=["pilot", "external", "codex"], required=True)
    q.add_argument("--command", type=json.loads)
    q.add_argument("--model")
    q.add_argument(
        "--cargo-cache",
        action="store_true",
        help="copy cached crates.io inputs into private worker homes",
    )
    for name in ("source", "binary", "out"):
        q.add_argument("--" + name, type=Path)
    for name in ("base", "head", "sha256"):
        q.add_argument("--" + name)
    for name, default in [
        ("workers", 4),
        ("seconds", 900),
        ("limit", 3),
        ("judges", 2),
        ("seed", 1),
    ]:
        q.add_argument("--" + name, type=int, default=default)
    a = p.parse_args()
    os.umask(0o077)
    return 0 if (analyze(a.directory) if a.action == "analyze" else run(a)) else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["verify"]:
        sys.exit(
            subprocess.call(
                [
                    sys.executable,
                    "-IB",
                    str(Path(__file__).with_name("verification") / "verify.py"),
                    *sys.argv[2:],
                ]
            )
        )
    sys.exit(main())

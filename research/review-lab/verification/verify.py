"""Prepare immutable experiment inputs or replay a trusted bundle."""

import argparse, json, sys, time, os, threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prepare import prepare
from provision import SOURCE
from policy import reduce_rows, request, key
from transport import execute, sha
from worker import fingerprint


def batch(requests, run, emit, workers=2):
    # Only exact repeats within this invocation share work. One row per execution.
    futures = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for index, req in enumerate(requests):
            ident = key(req)
            if ident in futures:
                emit("coalesced", index=index, cached_from=ident)
                continue
            emit("queued", index=index, id=ident, request=req)
            futures[ident] = pool.submit(run, ident, req)
        return [f.result() for f in futures.values()]


def replay(bundle, out, workers=1):
    start = time.monotonic()
    plan = json.loads((bundle / "plan.json").read_text())
    probe = bundle / "probe.py"
    pinned = plan.get("decision_components", {})
    if set(pinned) != {
        "policy.py",
        "verify.py",
        "transport.py",
        "analyze.py",
        "audit.py",
    } or any(sha(HERE / name) != digest for name, digest in pinned.items()):
        raise ValueError("decision component drift")
    if sha(HERE / "worker.py") != plan["worker"] or sha(probe) != plan["oracle"]:
        raise ValueError("worker or oracle drift")
    for role, meta in plan["sources"].items():
        if fingerprint(bundle / "sources" / role) != meta["digest"] or (
            "patch" in meta and sha(bundle / (role + ".patch")) != meta["patch"]
        ):
            raise ValueError("input drift: " + role)
    out.mkdir(parents=True)
    lock = threading.Lock()

    def emit(event, **fields):
        with lock, (out / "events.jsonl").open("a") as log:
            print(
                json.dumps(
                    dict(
                        event=event,
                        elapsed_ms=round((time.monotonic() - start) * 1000, 2),
                        **fields,
                    )
                ),
                file=log,
            )

    def run(ident, req):
        role = req["role"]
        cold = req["attempt"] > 0
        emit("started", id=ident)
        try:
            row = execute(
                bundle / "sources" / role,
                probe,
                dict(
                    id=ident,
                    base=role == "base",
                    source=plan["sources"][role]["digest"],
                    package=plan["package"],
                    bin=plan["bin"],
                    timeout=req["timeout"],
                ),
                plan["image"],
                cold,
            )
        except Exception as e:
            row = dict(error=repr(e), id=ident, image=plan["image"], cold=cold)
        row.update(role=role, attempt=req["attempt"])
        path = out / (ident + ".json")
        path.write_text(json.dumps(row, indent=2) + "\n")
        emit("finished", id=ident, sha256=sha(path), error=row.get("error"))
        print(
            role, req["attempt"], row.get("wall_ms"), row.get("error", ""), flush=True
        )
        return row

    requests = [
        request(plan, r, i) for i in range(plan["repetitions"]) for r in plan["sources"]
    ]
    rows = batch(requests, run, emit, workers)
    summary = dict(
        reduce_rows(plan, rows),
        plan=key(plan),
        workers=workers,
        wall_s=round(time.monotonic() - start, 2),
    )
    emit("verdict", **summary)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))
    return summary


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--config", type=Path, default=HERE / "pr67.json")
    group.add_argument("--replay", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--source", type=Path, default=SOURCE)
    p.add_argument("--tool", type=Path, help="Path to the pinned coordinator")
    p.add_argument("--workers", type=int, default=1)
    a = p.parse_args()
    out = a.out.resolve()
    if a.replay:
        bundle = a.replay.resolve()
    else:
        if not a.tool:
            p.error("--tool is required for preparation")
        out.mkdir(parents=True)
        bundle = out / "bundle"
        prepare(a.config.resolve(), bundle, a.source, a.tool)
        out = out / "run"
    result = replay(bundle, out, a.workers)
    return 0 if result["confirmed"] and result["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main())

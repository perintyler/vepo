"""Frozen control data plus optional live BABA runs and process isolation timing."""

import os, collections, sys, json, math, time, tempfile, argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verify import batch
from policy import suite_status
from transport import execute
from worker import fingerprint
from fixtures import test_identity_oracle, provenance_oracle
from historical import repeat


def controls(folder, live=False):
    result = {}
    for name in ["historical_41061bc", "merged_bdc22236"]:
        path = folder / (name + ".json")
        archived = json.loads((HERE / "fixtures" / path.name).read_text())
        if live:
            repeat(str(path), os.environ[name.upper() + "_BINARY"], archived["sha256"])
        data = json.loads(path.read_text())
        assert data["sha256"] == archived["sha256"]
        assert set(data["modes"]) == {
            "warm",
            "overlap",
            "fresh",
            "override",
            "config",
            "explicit",
        }
        rows = []
        for mode, m in data["modes"].items():
            assert [r["label"] for r in m["rows"]] == list("baba")
            for i, r in enumerate(m["rows"]):
                status = suite_status(r["stdout"], r["exit"], ["only_" + r["label"]])
                prev = m["rows"][i - 1]
                wrong = (
                    name.startswith("historical")
                    and mode not in ("fresh", "warm")
                    and i % 2 == 1
                )
                assert status == (
                    "false_pass" if wrong else "failed" if i % 2 else "passed"
                )
                assert len(r["exe_sha256"]) == 64
                if i % 2:
                    assert (
                        r["id"] != prev["id"]
                        and (r["exe_sha256"] == prev["exe_sha256"]) == wrong
                    )
                rows.append(dict(mode=mode, index=i, status=status))
        result[name] = dict(
            counts=dict(collections.Counter(r["status"] for r in rows)), rows=rows
        )
    return result


def frozen():
    cases = []
    for name in ["fixtures", "holdout_blind"]:
        for c in json.loads((HERE / "fixtures" / (name + ".json")).read_text()):
            t = test_identity_oracle.verify_evidence(c["payload"])["ok"]
            p = provenance_oracle.evaluate_evidence(c["payload"], **c["cli_flags"])[
                "ok"
            ]
            assert (t, p) == (
                c["expected_test_identity_ok"],
                c["expected_provenance_ok"],
            )
            cases.append(dict(case=c["id"], identity=t, provenance=p))
    return cases


def smoke(image, n=10):
    events = []
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "input").write_text("control")
        source = fingerprint(root)

        def run(ident, req):
            row = execute(
                root,
                HERE / "smoke.py",
                dict(id=ident, base=False, source=source, timeout=20),
                image,
            )
            assert (
                row["source_after"] == source
                and row["probes"][0]["ok"]
                and not row.get("error")
            )
            return row

        requests = [dict(attempt=i, source=source, image=image) for i in range(n)]
        start = time.monotonic()
        rows = batch(
            requests * 2,
            run,
            lambda event, **fields: events.append(dict(event=event, **fields)),
        )
        elapsed = time.monotonic() - start
        assert (
            len({r["probes"][0]["evidence"]["marker"] for r in rows}) == len(rows) == n
        )

        def percentile(p):
            return sorted(r["wall_ms"] for r in rows)[math.ceil(p * n) - 1]

        return dict(
            events=events,
            rows=rows,
            wall_s=round(elapsed, 3),
            p50_ms=percentile(0.5),
            p95_ms=percentile(0.95),
        )


if not __debug__:
    raise RuntimeError("assertions required")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--bundle", type=Path, default=HERE / "evidence/bundle")
    p.add_argument("--live", action="store_true")
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    image = json.loads((a.bundle / "plan.json").read_text())["image"]
    result = dict(archived=controls(HERE / "fixtures"), oracles=frozen())
    if a.live:
        result["live"] = controls(a.out, True)
    elif (a.out / "merged_bdc22236.json").exists():
        result["live"] = controls(a.out)
    for k, v in [("native", None), ("container", image)]:
        result[k] = smoke(v)
        print(k, result[k]["p50_ms"], result[k]["p95_ms"])
    (a.out / "bench.json").write_text(json.dumps(result, indent=2) + "\n")

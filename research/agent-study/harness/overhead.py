"""Timing and spending decomposition. A removal estimate is an upper bound on fixed-path savings."""

import collections
import json
import statistics
from pathlib import Path

D = Path(__file__).resolve().parent
rows = [json.loads(p.read_text()) for p in sorted(D.glob("runs/*/*/*/result.json"))]


def calc(rs):
    seconds = 0
    effort = 0
    outputs = 0
    cumulative = 0
    calls = 0
    failed = 0
    multi = 0
    winners = 0
    allpass = 0
    seen = 0
    latencies = []
    checks = []
    observations = []
    used = 0
    peak = 0
    for r in rs:
        if not r["usage"]:
            continue
        seen += 1
        u = r["usage"]
        effort += r["usd"]
        outputs += u["output_tokens"] / 1e5
        seconds += r["wall_s"]
        trials = r["trials"]
        batches = collections.defaultdict(list)
        for t in trials:
            batches[t["call"]].append(t)
            checks.append(t["ms"] or 0)
        calls += len(batches)
        for group in batches.values():
            latencies.append(max(t["wall"] for t in group))
            if len(group) > 1:
                multi += 1
                winners += int(
                    any(t["sha"] == r["sha"] and i > 0 for i, t in enumerate(group))
                )
                allpass += int(all(t["verdict"] == "pass" for t in group))
        cumulative += sum(t["ms"] or 0 for t in trials) / 1000
        if r["memory"]:
            used += 1
        peak = max(peak, u["output_tokens"])
        events = (
            (D / "runs" / r["rep"] / r["task"] / r["arm"] / "events.jsonl")
            .read_text()
            .splitlines()
        )
        observations.append(
            sum(
                json.loads(x)["type"] == "item.completed"
                and json.loads(x)["item"]["type"] == "command_execution"
                for x in events
            )
        )
    return dict(
        priced=seen,
        api_usd=effort,
        wall_s=seconds,
        output_usd=outputs,
        input_usd=effort - outputs,
        commands=sum(observations),
        calls=calls,
        batch_s=sum(latencies),
        batch_fraction=sum(latencies) / seconds if seconds else None,
        median_check_ms=statistics.median(checks) if checks else None,
        check_cpu_proxy_worker_s=cumulative,
        multi_batches=multi,
        both_passed=allpass,
        selected_second=winners,
        received_memory=used,
        peak_output=peak,
        zero_helper_scenario_s=seconds - sum(latencies),
    )


allrows = {a: calc([r for r in rows if r["arm"] == a]) for a in "ABC"}
sets = {
    a: {(r["task"], r["rep"]) for r in rows if r["arm"] == a and r["usage"]}
    for a in "ABC"
}
common = set.intersection(*sets.values())
paired = {
    a: calc([r for r in rows if r["arm"] == a and (r["task"], r["rep"]) in common])
    for a in "ABC"
}
(D / "overhead.json").write_text(
    json.dumps(dict(reported=allrows, complete_triplets=paired), indent=2) + "\n"
)
for a, v in paired.items():
    print(a, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in v.items()})

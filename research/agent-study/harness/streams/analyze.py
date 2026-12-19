"""Reconcile model usage, visible receipts, selections, traces and private verdicts."""

import collections
import csv
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools

from grade import freeze
from measure import ORDER, S, folder, parse, read, sha, write
from policy import best, eligible


def main():
    seal = freeze()
    choices = read(S / "prior_choices.json")
    participants = []
    events = []
    threads = set()
    pool = collections.Counter()
    stats = collections.defaultdict(collections.Counter)
    rows = []
    for rep in ["1", "2"]:
        for t in ORDER:
            policy = choices[rep][t]
            grade = read(S / "verification" / rep / (t + ".json"))
            assert grade["seal"] == seal
            scores = grade["scores"]
            m = S / "matrix" / rep / t
            matrix = read(m / "receipt.json")
            for a in ["A", "V"]:
                d = folder(rep, t, a)
                r = read(d / "result.json")
                history = parse(d / "events.jsonl")
                u = r["usage"]
                tid = history[0]["thread_id"]
                assert tid not in threads and not r["memory"]
                threads.add(tid)
                assert (
                    next(
                        (x["usage"] for x in history if x["type"] == "turn.completed"),
                        None,
                    )
                    == u
                )
                if u:
                    assert (
                        abs(
                            r["usd"]
                            - (
                                2 * u["input_tokens"]
                                - 1.9 * u["cached_input_tokens"]
                                + 10 * u["output_tokens"]
                            )
                            / 1e6
                        )
                        < 1e-7
                    )
                trials = r["trials"]
                assert trials == parse(d / "executions.jsonl")
                ok = r.get("public", r.get("public_pass"))
                key = "A" if a == "A" else policy["B"]
                if ok:
                    assert (
                        sha(d / "submission.py")
                        == r["sha"]
                        == next(
                            x["sha"]
                            for x in trials
                            if x["sha"] == r["sha"] and x["verdict"] == "pass"
                        )
                    )
                passed = bool(eligible(r) and ok and scores[key]["passed"])
                if passed:
                    assert scores[key]["artifact"] == r["sha"]
                first = min(
                    (
                        x["timestamp"] - x["origin"]
                        for x in trials
                        if passed and x["sha"] == r["sha"] and x["verdict"] == "pass"
                    ),
                    default=None,
                )
                participants.append(
                    dict(
                        rep=rep,
                        task=t,
                        arm=a,
                        eligible=eligible(r),
                        public=ok,
                        verified=passed,
                        usd=r["usd"],
                        usage=u,
                        wall_s=r["wall_s"],
                        setup_s=r["setup_s"],
                        first_verified_s=first,
                        attempts=len(trials),
                        repeat_checks=len(trials) - len({x["sha"] for x in trials}),
                        nonfinal_ms=sum(
                            x["ms"] or 0 for x in trials if x["sha"] != r.get("sha")
                        ),
                        nonverified_ms=sum(
                            x["ms"] or 0
                            for x in trials
                            if not passed or x["sha"] != r.get("sha")
                        ),
                        sha=r.get("sha"),
                    )
                )
            for phase, path in [("agent", d), ("probes", m)]:
                for e in parse(path / "trace.jsonl"):
                    events.append(
                        dict(
                            rep=rep,
                            task=t,
                            phase=phase,
                            command=e.get("command") or e["args"][0],
                            duration_us=e["duration_us"],
                            outcome=e["outcome"],
                        )
                    )
            plain = read(m / "sequential.json") if trials else []
            assert [(x["sha"], x["verdict"]) for x in trials] == [
                (x["sha"], x["verdict"]) for x in plain
            ]
            pool.update(
                proposals=len(trials),
                public_pass=len(matrix["checks"]),
                correct=sum(scores[i]["passed"] for i in matrix["checks"]),
                flagged=sum(
                    any(v is False for v in flags.values())
                    for flags in matrix["checks"].values()
                ),
                unknown=sum(
                    v is None
                    for flags in matrix["checks"].values()
                    for v in flags.values()
                ),
                possible=any(scores[i]["passed"] for i in matrix["checks"])
                and eligible(r),
                git_trial_s=max((x["wall"] for x in plain), default=0),
                vepo_trial_s=max((x["wall"] for x in trials), default=0),
                matrix_s=matrix["probe_s"] + matrix.get("probe_setup", 0),
                grade_s=sum(x["grade_s"] for x in scores.values()),
            )
            base = policy["B"]
            policies = {
                "B": {base: 1},
                "all": {policy["full"]: 1},
                **{str(k): v["votes"] for k, v in enumerate(policy["exposure"])},
            }

            def good(i):
                return bool(i != "none" and scores[i]["passed"])

            for mode, votes in policies.items():
                n = {"B": 0, "all": 8}.get(mode, 2)
                counts = collections.Counter()
                for i, w in votes.items():
                    counts.update(
                        correct=w * good(i),
                        wrong=w * (i != "none" and not good(i)),
                        abstain=w * (i == "none"),
                        rescued=w * (not good(base) and good(i)),
                        lost=w * (good(base) and not good(i)),
                        switched=w * (base != i),
                    )
                counts["profiles"] = n * len(matrix["checks"])
                if mode.isdigit():
                    counts["profiles_detecting_current_error"] = sum(
                        policy["exposure"][int(mode)]["profiles"].get(name, 0)
                        for name in policy["hits"]
                    )
                    history = [
                        choices[rep][other]["hits"] for other in ORDER if other != t
                    ]

                    def reused(rows):
                        seen = set(itertools.chain.from_iterable(rows))
                        pairs = best(rows)
                        return sum(
                            len(seen.intersection(pair)) for pair in pairs
                        ) / len(pairs)

                    counts["previously_successful_profiles"] = statistics.mean(
                        reused(rows)
                        for rows in itertools.combinations(history, int(mode))
                    )
                    counts["profile_shift"] = (
                        sum(
                            abs(
                                policy["exposure"][int(mode)]["profiles"].get(name, 0)
                                - 0.25
                            )
                            for name in [
                                "empty",
                                "singleton",
                                "uneven",
                                "options",
                                "constructed",
                                "first",
                                "prefix",
                                "callbacks",
                            ]
                        )
                        / 2
                    )
                stats[mode].update(counts)
                rows.append(dict(rep=rep, task=t, mode=mode, **counts))
    assert len(threads) == 32
    for file, data in [("episodes", participants), ("telemetry", events)]:
        (S / (file + ".jsonl")).write_text("".join(json.dumps(r) + "\n" for r in data))
    with (S / "policy.csv").open("w") as f:
        writer = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for row in rows for k in row))
        )
        writer.writeheader()
        writer.writerows(rows)
    arms = {}
    for a in ["A", "V"]:
        group = [p for p in participants if p["arm"] == a]
        good = [p["first_verified_s"] for p in group if p["verified"]]
        arms[a] = {
            k: sum(p[k] for p in group)
            for k in [
                "eligible",
                "public",
                "verified",
                "wall_s",
                "attempts",
                "repeat_checks",
                "nonfinal_ms",
                "nonverified_ms",
            ]
        }
        arms[a].update(
            metered=sum(p["usage"] is not None for p in group),
            reported_usd=sum(p["usd"] or 0 for p in group),
            median_to_verified=statistics.median(good) if good else None,
        )
    A, V = arms["A"], arms["V"]
    assert abs(stats["B"]["correct"] - V["verified"]) < 1e-8
    ratio = V["verified"] / A["verified"] if A["verified"] else None
    comparisons = dict(
        verified_per_dollar=ratio * A["reported_usd"] / V["reported_usd"]
        if ratio and A["metered"] == V["metered"] == 16
        else None,
        verified_per_second=ratio * A["wall_s"] / V["wall_s"] if ratio else None,
    )
    result = dict(
        arms=arms,
        comparisons=comparisons,
        pool=pool,
        selectors=stats,
        commands=collections.Counter(x["phase"] for x in events),
        command_status=collections.Counter(x["outcome"] for x in events),
    )
    write(S / "summary.json", result)
    print(
        json.dumps(
            {**result, "selectors": {k: stats[k] for k in ["B", "0", "7", "all"]}},
            indent=1,
        )
    )


if __name__ == "__main__":
    main()

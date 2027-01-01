"""Enumerate only the registered three- and six-path diagnostic fixtures."""
from functools import cache
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fixture(groups):
    all_paths = (1 << (3 * groups)) - 1
    losses = (0,) + tuple(mask << (3 * group) for group in range(groups) for mask in (3, 5, 6))
    worlds = (1 << len(losses)) - 1
    erases = tuple(sum(1 << w for w, lost in enumerate(losses) if q & lost)
                   for q in range(all_paths + 1))

    @cache
    def solve(candidates, received, labels):
        if candidates.bit_count() == 1:
            world = candidates.bit_length() - 1
            if not labels or received == (all_paths ^ losses[world]):
                return (0, 0)
        best = (3 * groups + 1, 0)
        for query in range(1, all_paths + 1):
            failure = candidates & erases[query]
            success = candidates ^ failure
            after = received | query if labels else 0
            if not success or (not failure and after == received):
                continue
            depth = solve(success, after, labels)[0]
            if failure:
                depth = max(depth, solve(failure, received, labels)[0])
            best = min(best, (1 + depth, query))
        assert best[1]
        return best

    damaged = solve(worlds ^ 1, 0, False)[0]
    adaptive = solve(worlds, 0, True)[0]
    assert adaptive == damaged + 1
    nodes = []

    def compile_node(candidates, received):
        depth, query = solve(candidates, received, True)
        slot = len(nodes)
        nodes.append(None)
        if depth == 0:
            nodes[slot] = [0, candidates.bit_length() - 1, 0]
        else:
            failure = candidates & erases[query]
            success = candidates ^ failure
            f = compile_node(failure, received) if failure else 255
            s = compile_node(success, received | query)
            nodes[slot] = [query, f, s]
        return slot

    compile_node(worlds, 0)
    fixed = [sum(1 << (3 * group + local) for group in range(groups)) for local in range(3)]
    if groups == 2:
        fixed += [7, 56]
    rows = []
    transcripts = set()
    for world, lost in enumerate(losses):
        live = all_paths ^ lost
        received = calls = requested = cursor = 0
        while nodes[cursor][0]:
            query, failure, success = nodes[cursor]
            calls += 1
            requested += query.bit_count()
            if query & lost:
                cursor = failure
            else:
                received |= query
                cursor = success
        assert nodes[cursor][1] == world and received == live
        fixed_received = 0
        transcript = tuple(not (query & lost) for query in fixed)
        for query, success in zip(fixed, transcript):
            if success:
                fixed_received |= query
        assert fixed_received == live and transcript not in transcripts
        transcripts.add(transcript)
        rows.append({"lost": lost, "adaptive": [calls, requested],
                     "fixed": [len(fixed), sum(q.bit_count() for q in fixed)]})
    assert max(row["adaptive"][0] for row in rows) == adaptive
    return {"groups": groups, "losses": losses, "damaged_diagnosis": damaged, "adaptive": adaptive,
            "nodes": nodes, "fixed": fixed, "per_world": rows}


runs = [fixture(groups) for groups in (1, 2)]
assert [run["adaptive"] for run in runs] == [3, 4]
(HERE / "oracle.json").write_text(json.dumps(runs, indent=2) + "\n")
for run in runs:
    print(run)

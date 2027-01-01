"""Check a compiled line patch against each eligible pinned Git file history."""
from collections import Counter
from dataclasses import replace
from itertools import pairwise
import json

from git_line_order import TIP, load, lines, metrics, packets, serial
from line_order import END, START, File
from line_plan import compile_history


def rebase(group, creator):
    # Incoming stable names use label zero. Reserve all positive job numbers.
    def rename(t):
        if t in (START, END):
            return t
        return (0 if t[0] == creator else t[0]+1, t[1])
    return [replace(h, span=tuple(map(rename, h.span))) for h in group]


def check(versions, original, rank, totals):
    creator, body = versions[0]
    initial = lines(body)
    word = tuple(((0, i), value) for i, value in enumerate(initial))
    jobs = [(j+1, rebase(group, creator)) for j, group in original.items()]
    alternate = sorted(jobs, key=lambda item: rank[item[0]-1])
    plan = compile_history(jobs)
    assert plan is not None and plan == compile_history(alternate)
    state = File(0, initial)
    for job, group in alternate:
        state.apply(job, group)
    result = plan.apply(word)
    assert result == tuple(state.items()) and state.read() == versions[-1][1]

    # Independently install the disjoint splices on one immutable snapshot.
    successor = dict(pairwise([START, *(t for t, _ in word), END]))
    data = dict(word)
    splices = list(plan.splices())
    used = set()
    for before, payload in splices:
        for pair in pairwise(before):
            assert pair not in used and successor[pair[0]] == pair[1]
            used.add(pair)
        data.update(payload)
        new = [before[0], *(t for t, _ in payload), before[-1]]
        successor.update(pairwise(new))
    rebuilt = []
    t = successor[START]
    while t != END:
        rebuilt.append((t, data[t]))
        t = successor[t]
    assert tuple(rebuilt) == result
    assert used <= plan.required

    count = sum(len(group) for _, group in jobs)
    totals['files'] += 1
    totals['unchanged_after_creation'] += not jobs
    totals['strictly_fewer_splices'] += len(splices) < count
    totals['more_splices'] += len(splices) > count
    totals['reordered_files'] += jobs != alternate
    totals['before_splices'] += count
    totals['after_splices'] += len(splices)
    totals['before_reads'] += sum(len({pair for h in group for pair in pairwise(h.span)})
                                  for _, group in jobs)
    totals['after_reads'] += len(plan.required)
    totals['read_only_links'] += len(plan.required - used)
    totals['before_payload_bytes'] += sum(len(line) for _, group in jobs
                                         for h in group for line in h.payload)
    totals['after_payload_bytes'] += sum(len(line) for _, line in plan.payload)
    if plan.required:
        # One extra unrelated old name breaks exactly one required adjacency.
        left, _ = min(plan.required)
        at = 0 if left == START else left[1]+1
        perturbed = word[:at] + (((0, len(word)), b'new'),) + word[at:]
        assert plan.apply(perturbed) is None
        totals['perturbed'] += 1


def main():
    if not __debug__:
        raise RuntimeError('replay requires assertions enabled')
    ids, _, regular, opaque, source = load()
    edges = serial(opaque)
    costs = Counter()
    calls = {p: packets(v, 3, edges, costs) for p, v in regular.items()}
    _, rank, _ = metrics(len(ids), edges)
    totals = Counter()
    for p, versions in regular.items():
        check(versions, calls[p], rank, totals)
    print(json.dumps(dict(tip=TIP, context=3, serial_paths=len(opaque), source=source,
                          materialization=costs, results=totals), indent=2))


if __name__ == '__main__':
    main()

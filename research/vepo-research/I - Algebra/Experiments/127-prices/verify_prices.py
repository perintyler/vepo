"""Check the stored scheduling proofs and replay their typed transactions."""

from collections import Counter, defaultdict
from itertools import pairwise
import json
from pathlib import Path

from git_replay import TIP, Index, changes, fold, git, snapshot
from guards import Plan, compose, prefixes
from prices import check


def history():
    ids = git('rev-list', '--first-parent', '--reverse', TIP).decode().splitlines()
    jobs = [changes(a, b) for a, b in zip([None]+ids, ids)]
    paths = defaultdict(list)
    for i, job in enumerate(jobs):
        for path, old, new in job:
            seq = paths[path]
            assert (seq[-1][1] if seq else None) == old
            seq.append((i, new))
    assert all(not any(p in paths for p in prefixes(path)) for path in paths)
    counts = Counter((i, j) for seq in paths.values()
                     for (i, _), (j, _) in pairwise(seq))
    return jobs, [(i, j, w) for (i, j), w in counts.items()], len(paths)


def verify():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    jobs, edges, count = history()
    ref = fold([e for job in jobs for e in job], Counter())
    final = snapshot(TIP)
    assert ref is not None
    n = len(jobs)
    for h in (3, 4):
        path = Path(__file__).with_name(f'cert{h}.json')
        x, scale, f = json.loads(path.read_text())
        costs = [[abs(i*h//n-p) for p in range(h)] for i in range(n)]
        z = check(costs, edges, x, scale, f)
        assert z.certified
        idx, total, roots = Index(), Plan(), 0
        for phase in range(h):
            edits = [e for i, job in enumerate(jobs) if x[i] == phase for e in job]
            plan = fold(edits, Counter())
            roots += len(plan.roots)
            assert idx.execute(plan)
            total = compose(total, plan)
        assert total == ref and idx.files == final
        assert roots == count+sum(w for i, j, w in edges if x[i] != x[j])
        print(TIP, h, z.price, z.lower, z.scale, roots, idx.work['write'])


if __name__ == '__main__':
    verify()

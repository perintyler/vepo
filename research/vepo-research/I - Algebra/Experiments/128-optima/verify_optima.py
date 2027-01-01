"""Recover both optimum relations from the priced Git instances."""

from collections import Counter
from itertools import product
import json
from pathlib import Path

from git_replay import TIP, Index, fold, snapshot
from optima import autonomy, recover
from verify_prices import history


def verify():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    jobs, edges, _ = history()
    n = len(jobs)
    ref = fold([e for job in jobs for e in job], Counter())
    final = snapshot(TIP)
    assert ref is not None
    for h, name in [(3, 'all3.json'), (4, 'cert4.json')]:
        x, q, f = json.loads(Path(__file__).with_name(name).read_text())
        costs = [[abs(i*h//n-p) for p in range(h)] for i in range(n)]
        z = recover(costs, edges, x, q, f)
        a = autonomy(z)
        accepted = set()
        orders = set()
        for y in product(*z.domains):
            if not z.accepts(y):
                continue
            assert all(y[i] <= y[j] for i, j, _ in edges)
            assert sum(c[b] for c, b in zip(costs, y))+sum(
                w for i, j, w in edges if y[i] != y[j]) == z.price
            accepted.add(y)
            orders.add(tuple(sorted(range(n), key=y.__getitem__)))
        assert len(accepted) == a.schedules
        assert all(y in accepted for y in product(*a.menus))
        for order in sorted(orders):
            index = Index()
            for i in order:
                index.serial(jobs[i])
            assert index.files == final
            assert fold([e for i in order for e in jobs[i]], Counter()) == ref
        print(h, z.price, z.slack, z.ceiling, q, a.schedules, a.volume, a.largest,
              a.tested, len(orders), [(i, d) for i, d in enumerate(a.menus) if len(d) > 1])


if __name__ == '__main__':
    verify()

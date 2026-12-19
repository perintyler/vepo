import itertools
import random

from independent import cases, oracle


def reduce(n, obs):
    if not 0 <= n <= 16:
        raise ValueError("small tables only")
    rows = {
        m: v[0] if v and len(set(v)) == 1 and v[0] in ("pass", "fail") else "unknown"
        for m, v in obs.items()
    }
    missing = sorted(set(range(1 << n)) - rows.keys())
    witnesses = {}
    unresolved = {}
    for m in sorted(rows):
        if rows[m] != "fail" or m == 0:
            continue
        sub = [i for i in range(m) if i & m == i]
        if any(rows.get(i) == "fail" for i in sub):
            continue
        blockers = [i for i in sub if rows.get(i) != "pass"]
        if blockers:
            unresolved[m] = blockers
        else:
            witnesses[m] = sub
    return dict(
        certified=list(witnesses),
        passing_subsets=witnesses,
        blocked=unresolved,
        untested=missing,
        unknown=[m for m, v in rows.items() if v == "unknown"],
        base=rows.get(0, "untested"),
    )


def hunt(n, table, budget, linear=False):
    full = (1 << n) - 1
    seen = {}

    def ask(m):
        if m not in seen and len(seen) < budget and m in table:
            seen[m] = table[m]
        return seen.get(m)

    ask(0)
    ask(full)
    if linear:
        cur = full
        if seen.get(cur) == ["fail"]:
            for i in range(n):
                m = cur & ~(1 << i)
                if ask(m) == ["fail"]:
                    cur = m
    else:
        for size in range(1, n):
            for bits in itertools.combinations(range(n), size):
                m = sum(1 << i for i in bits)
                if any(v == ["fail"] and k & m == k for k, v in seen.items()):
                    continue
                ask(m)
    return dict(order=list(seen), calls=len(seen), **reduce(n, seen))


def test():
    rng = random.Random(1218)
    data = list(cases()) + [
        ("masked", 3, {i: ["fail" if i == 3 else "pass"] for i in range(8)}),
        ("base", 2, {0: ["fail"], 1: ["fail"]}),
    ]
    for i in range(1000):
        n = rng.randrange(1, 7)
        data.append(
            (
                str(i),
                n,
                {
                    j: rng.choice(
                        [
                            ["pass"],
                            ["fail"],
                            ["pass", "fail"],
                            ["unknown"],
                            ["conflict"],
                        ]
                    )
                    for j in range(1 << n)
                    if rng.random() < 0.9
                },
            )
        )
    for name, n, obs in data:
        assert reduce(n, obs)["certified"] == oracle(n, obs), name
        assert hunt(n, obs, 1 << n)["certified"] == oracle(n, obs), name
    return dict(
        checked=len(data),
        examples={k: reduce(n, v) for k, n, v in data[:10]},
        budget=hunt(3, data[8][2], 4),
    )

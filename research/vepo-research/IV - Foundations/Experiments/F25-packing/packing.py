"""Exact small-instance trees for overlapping losses. See PACKING.md."""
from functools import cache


def pack(sizes, depth, *, charge=lambda: None):
    """One row per group, one integer transcript per local survivor, or None."""
    sizes = tuple(sizes)
    if type(depth) is not int or depth < 0 or any(type(k) is not int or k < 1 for k in sizes):
        raise ValueError("positive group sizes and nonnegative depth required")

    @cache
    def bound(t, k):
        charge()
        if k == 1:
            return 1 << t
        if k > t + 1:
            return 0
        return min((1 << t) // k, bound(t-1, k) + bound(t-1, k-1))

    def place(t, items):
        # Singletons can occupy arbitrary holes. Larger groups are exchangeable.
        charge()
        order = sorted((i for i, k in enumerate(items) if k > 1), key=items.__getitem__,
                       reverse=True)
        if sum(items) > 1 << t:
            return None
        codes = solve(t, tuple(items[i] for i in order))
        if codes is None:
            return None
        taken = {word for row in codes for word in row}
        holes = (word for word in range(1 << t) if word not in taken)
        rows = dict(zip(order, codes))
        return tuple(rows[i] if i in rows else (next(holes),) for i in range(len(items)))

    @cache
    def solve(t, groups):
        charge()
        if not groups:
            return ()
        if any(i > bound(t, k) for i, k in enumerate(groups, 1)):
            return None
        half = 1 << (t-1)

        def split(i, left, right, prev):
            charge()
            if sum(left) > half or sum(right) > half:
                return None
            if i == len(groups):
                l = place(t-1, [k for k in left if k])
                if l is None:
                    return None
                r = place(t-1, [k for k in right if k])
                if r is None:
                    return None
                a, b = iter(l), iter(r)
                result = []
                for x, y in zip(left, right):
                    prefix = next(a) if x else ()
                    suffix = tuple(half + w for w in next(b)) if y else ()
                    result.append(prefix + suffix)
                return tuple(result)
            k = groups[i]
            first = prev if i and groups[i-1] == k else 0
            for option in range(first, 3):
                x = (1, k, 0)[option]
                result = split(i+1, left+(x,), right+(k-x,), option)
                if result is not None:
                    return result
            return None

        return split(0, (), (), 0)

    return place(depth, sizes)


def acquire(sizes, budget, probe, *, charge=lambda: None):
    """Use None for an anonymous erasure. Success maps every requested index to its label."""
    sizes = tuple(sizes)
    if not sizes or any(type(k) is not int or k < 2 for k in sizes):
        raise ValueError("the physical model requires groups of size at least two")
    if type(budget) is not int or budget < 1:
        raise ValueError("positive budget required")
    codes = pack(sizes, budget-1, charge=charge)
    if codes is None:
        raise ValueError("deadline infeasible")
    losses = {}
    start = 0
    for k, row in zip(sizes, codes):
        group = frozenset(range(start, start+k))
        for j, word in enumerate(row):
            losses[word] = group - {start+j}
        start += k
    pool = frozenset(range(start))
    labels = {}

    def ask(paths):
        charge()
        answer = probe(paths)
        if answer is None:
            return False
        if set(answer) != paths or any(answer[i] != labels[i] for i in paths & labels.keys()):
            raise ValueError("incomplete or inconsistent labels")
        labels.update(answer)
        return True

    erased = False
    active = list(losses)
    for shift in reversed(range(budget-1)):
        if len(active) == 1:
            break
        yes = [w for w in active if not (w >> shift) & 1]
        no = [w for w in active if (w >> shift) & 1]
        if not yes or not no:
            continue
        safe = pool.difference(*(losses[w] for w in yes))
        success = ask(safe)
        erased |= not success
        active = yes if success else no
    lost = losses[active[0]]
    if erased:
        # A damaged world is certain after an erasure. Along an all-success
        # route the last genuine split already collected its full complement.
        missing = pool - lost - labels.keys()
        if missing and not ask(missing):
            raise ValueError("contradictory loss")
    else:
        if ask(lost):
            lost = frozenset()
    if set(labels) != pool - lost:
        raise ValueError("inconsistent coverage")
    return lost, labels

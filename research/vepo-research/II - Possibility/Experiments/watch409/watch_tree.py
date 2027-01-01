"""Weighted membership trees with independently checkable lower bounds."""

from collections import Counter, defaultdict


def require(ok):
    if not ok:
        raise ValueError("watch certificate failed")


class Budget(Counter):
    def charge(self, name, n):
        self[name] += n
        if self[name] > 40_000_000:
            raise OverflowError(name)


def survivors(words, neg, column, work):
    work.charge("probe_rows", len(words) + len(neg))
    groups = defaultdict(list)
    for word in words:
        groups[word[column]].append(word)
    samples = defaultdict(dict)
    for s, w in neg.items():
        if s[column] in groups:
            samples[s[column]][s] = w
    return [(byte, keys, samples[byte]) for byte, keys in sorted(groups.items())]


def choice(words, neg, free, work):
    """Minimize the next two survivor weights with a shared first probe."""
    best = None
    for i in free:
        extra = 0
        for _, keys, rows in survivors(words, neg, i, work):
            if rows:
                extra += sum(rows.values())
                require(len(free) >= 2)
                extra += min(sum(sum(r.values()) for _, _, r in survivors(keys, rows, j, work))
                             for j in free if j != i)
        if best is None or extra < best[0]:
            best = extra, i
            if extra == 0:
                break
    return best


def partition(words, counts):
    require(bool(words))
    n = len(words[0])
    require(n <= 64 and len(set(words)) == len(words))
    require(all(len(s) == n and s.isascii() for s in words))
    require(all(len(s) == n and type(w) is int and w > 0 for s, w in counts.items()))
    return tuple(range(n)), {s: w for s, w in counts.items() if s not in words}


def lower(words, counts, work):
    free, neg = partition(words, counts)
    base = sum(counts.get(s, 0) for s in words) * len(free) + sum(neg.values())
    return base + (choice(words, neg, free, work)[0] if neg else 0)


def check_tree(words, tree, free):
    """Every omitted byte rejects. Every compatible byte has a branch."""
    if tree is True:
        require(len(words) == 1 and not free)
        return
    i, branches = tree
    require(i in free and set(branches) == {s[i] for s in words})
    for byte, child in branches.items():
        check_tree([s for s in words if s[i] == byte], child, free - {i})


def build(words, counts, work):
    free, neg = partition(words, counts)

    def grow(keys, rows, remaining):
        if not remaining:
            require(not rows)
            return True
        i = choice(keys, rows, remaining, work)[1] if rows else remaining[0]
        rest = tuple(j for j in remaining if j != i)
        return i, {b: grow(d, r, rest) for b, d, r in survivors(keys, rows, i, work)}

    tree = grow(words, neg, free)
    check_tree(words, tree, set(free))
    return tree


def walk(tree, s):
    count = 0
    while isinstance(tree, tuple):
        i, branches = tree
        count += 1
        tree = branches.get(s[i], False)
    return count, tree


def certify(words, group, work):
    """Return None only on a strict pooled lower bound conflict."""
    pool = Counter()
    target = 0
    for _, counts, bound in group:
        pool.update(counts)
        target += bound
        work.charge("pool_rows", len(counts))
    if lower(words, pool, work) > target:
        return None
    tree = build(words, pool, work)
    for _, counts, bound in group:
        cost = 0
        for s, weight in counts.items():
            probes, hit = walk(tree, s)
            require(hit == (s in words))
            work.charge("replay_probes", probes)
            cost += weight * probes
        require(cost == bound)
    return tree

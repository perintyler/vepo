"""All pivotal counts and smallest witnesses for an indexed-line observation."""
from functools import lru_cache


def events(n, blocks, r, trim=True):
    """Candidate suppliers with owner-conditioned bounds and a missing sentinel."""
    prefix = [(0, 0)] * n
    choices = []
    lo = hi = 0
    for i, zero, one in blocks:
        if not 0 <= i < n or set(zero + one) - {'P', 'F'}:
            raise ValueError('invalid block')
        old = prefix[i]
        lo -= min(old)
        hi -= max(old)
        for b, string in enumerate((zero, one)):
            if string and (not trim or (lo + old[b] < r <= hi + old[b] + len(string))):
                choices.append((tuple(prefix), i, b, string))
        prefix[i] = old[0] + len(zero), old[1] + len(one)
        lo += min(prefix[i])
        hi += max(prefix[i])
    if not trim or lo < r:
        choices.append((tuple(prefix), None, None, None))
    return choices


def pivotal(n, blocks, r, *, separate=False, trim=True, difference=True):
    """For each bit, count changing 0-to-1 flips and give the least zero-mask.

    separate=True runs a distinct forward DP per target as a reference.
    Both algorithms include all changes involving a missing answer.
    """
    if r < 1 or n < 0:
        raise ValueError('invalid rank or bit count')
    choices = events(n, blocks, r, trim)
    kinds = {id(w): set(w) for _, _, _, w in choices if w}
    result = [(0, None)] * n
    work = dict(bound_terms=0, retained_pairs=0, events=len(choices), guards=0, visits=0, marked=0,
                forward=0, suffix=0, peak_layer=0, peak_cache=0)

    def plus(x, y):
        if not x[0]:
            return y
        if not y[0]:
            return x
        return x[0] + y[0], min(x[1], y[1])

    def label(word, pos):
        if word is None:
            return 'U'
        return word[r-pos-1] if pos < r <= pos+len(word) else None

    def possible(left, right):
        p, _, _, u = left
        q, _, _, v = right
        if u is None and v is None:
            return False
        if u and v and len(kinds[id(u)] | kinds[id(v)]) == 1:
            return False
        # j-k is a sum of common differences, with one marked exception.
        low = high = drop = lift = 0
        for (p0, p1), (q0, q1) in zip(p, q):
            a, b = sorted((p0-q0, p1-q1))
            low += a
            high += b
            drop = max(drop, a-(p0-q1))
            lift = max(lift, (p0-q1)-b)
        work['bound_terms'] += n
        left_span = min(r, len(u)) if u else r
        right_span = min(r, len(v)) if v else r
        return low-drop <= right_span-1 and high+lift >= 1-left_span

    def solve(left, right):
        p, a, x, u = left
        q, b, y, v = right

        def edge(i, s, t):
            return p[i][s], q[i][t], s << i

        common, marked = [], []
        for i in range(n):
            work['guards'] += 3
            common.append([edge(i, s, s) for s in (0,1)
                           if (i != a or s == x) and (i != b or s == y)])
            marked.append([edge(i, 0, 1)] if (i != a or x == 0) and
                          (i != b or y == 1) else [])

        def changed(j, k):
            l, h = label(u, j), label(v, k)
            return l and h and l != h

        def extend(table, edges):
            out = {}
            work['forward'] += len(table)
            work['visits'] += len(table)*len(edges)
            if work['visits'] > 6000000:
                raise OverflowError('visits')
            for (j, k), (cnt, mask) in table.items():
                for s, t, bit in edges:
                    key = j+s, k+t
                    if key[0] < r and key[1] < r:
                        out[key] = plus(out.get(key, (0, None)), (cnt, mask | bit))
            work['peak_layer'] = max(work['peak_layer'], len(out))
            if len(out) > 20000:
                raise OverflowError('layer')
            return out

        if separate:
            for i in range(n):
                table = {(0, 0): (1, 0)}
                for z in range(n):
                    table = extend(table, marked[z] if i == z else common[z])
                    if not table:
                        break
                for (j, k), val in table.items():
                    if changed(j, k):
                        result[i] = plus(result[i], val)
            return

        layers = [0]*(n+1)
        memo_entries = 0

        @lru_cache(None)
        def suffix(z, j, k):
            nonlocal memo_entries
            memo_entries += 1
            work['suffix'] += 1
            layers[z] += 1
            if layers[z] > 20000 or memo_entries > 100000:
                raise OverflowError('memo limit')
            work['peak_layer'] = max(work['peak_layer'], layers[z])
            if z == n:
                return (1, 0) if changed(j, k) else (0, None)
            total = (0, None)
            for s, t, bit in common[z]:
                work['visits'] += 1
                if work['visits'] > 6000000:
                    raise OverflowError('visits')
                if j+s < r and k+t < r:
                    count, mask = suffix(z+1, j+s, k+t)
                    if count:
                        total = plus(total, (count, mask | bit))
            return total

        table = {(0, 0): (1, 0)}
        for i in range(n):
            if not table:
                break
            for s, t, _ in marked[i]:
                work['visits'] += len(table)
                work['marked'] += len(table)
                if work['visits'] > 6000000:
                    raise OverflowError('visits')
                for (j, k), (c, pre) in table.items():
                    if j+s < r and k+t < r:
                        count, post = suffix(i+1, j+s, k+t)
                        if count:
                            result[i] = plus(result[i], (c*count, pre | post))
            table = extend(table, common[i])
        work['peak_cache'] = max(work['peak_cache'], suffix.cache_info().currsize)
        suffix.cache_clear()

    for left in choices:
        for right in choices:
            if not difference or possible(left, right):
                work['retained_pairs'] += 1
                solve(left, right)
    return result, work

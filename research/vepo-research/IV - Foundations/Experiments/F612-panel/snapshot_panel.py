"""Comparison panels robust to failures shared by snapshot endpoints."""

from dataclasses import dataclass

from change_point import _validate


@dataclass(frozen=True)
class Panel:
    history: tuple[str, ...]
    edges: tuple[tuple[int, int], ...]
    work: int

    @property
    def request(self):
        return tuple((self.history[a], self.history[b]) for a, b in self.edges)


def _support(n, demands, size, odd):
    # Edge (i,j,c) encodes prefix[j] >= prefix[i]+c.
    rules = [(0, n, size), (n, 0, -size)]
    for i in range(n):
        rules.extend(((i, i+1, 0), (i+1, i, -1)))
    for i, j, d in demands:
        if odd:
            lower = (d - n + size + j - i + 1) // 2
            upper = (size + j - i - d) // 2
        else:
            lower, upper = d, size-d
        rules.extend(((i+1, j+1, lower), (j+1, i+1, -upper)))

    prefix = [0] * (n+1)
    for _ in range(n+1):
        changed = False
        for i, j, c in rules:
            if prefix[i]+c > prefix[j]:
                prefix[j] = prefix[i]+c
                changed = True
        if not changed:
            return [i for i in range(n) if prefix[i+1] > prefix[i]]
    return None


def _pairs(sites):
    h = len(sites)//2
    return list(zip(sites[:h], sites[h:]))


def build(history, demands, *, max_work):
    """Minimize comparisons subject to required crossing matching sizes."""
    _validate(history, ())
    n = len(history)
    if type(demands) is not tuple or type(max_work) is not int or max_work < 1:
        raise ValueError("expected a demand tuple and positive allowance")
    for row in demands:
        if type(row) is not tuple or len(row) != 3 or any(type(x) is not int for x in row):
            raise ValueError("expected triples of integers")
        i, j, d = row
        if not 0 <= i < j < n-1 or not 1 <= d <= min(j-i, n-j+i):
            raise ValueError("invalid indices or impossible separation")

    # Try only even sizes. An unused endpoint can pad every odd solution
    # with fewer than n active vertices. At most n+1 trials altogether.
    work = (n+1)**2 * (2*n + 2 + 2*len(demands))
    if work > max_work:
        raise ValueError("relaxation allowance exceeded")
    for size in range(0, n+1, 2):
        sites = _support(n, demands, size, False)
        if sites is not None:
            return Panel(history, tuple(_pairs(sites)), work)
    for size in range(3, n+1, 2):
        sites = _support(n, demands, size, True)
        if sites is not None:
            used = set(sites)
            edges = _pairs([i for i in range(n) if i not in used])
            for i in range(size-1):
                a, z = sites[i], sites[(i+size//2) % size]
                edges.append((min(a, z), max(a, z)))
            return Panel(history, tuple(edges), work)
    raise RuntimeError("no witness for feasible demands")


def _ordered_edges(n, edges):
    if type(edges) is not tuple or len(edges) >= n:
        raise ValueError("expected a path forest")
    adj = [[] for _ in range(n)]
    for k, pair in enumerate(edges):
        if (type(pair) is not tuple or len(pair) != 2
                or any(type(i) is not int for i in pair)
                or not 0 <= pair[0] < pair[1] < n):
            raise ValueError("invalid endpoint pair")
        i, j = pair
        adj[i].append((k, j))
        adj[j].append((k, i))
    if any(len(xs) > 2 for xs in adj):
        raise ValueError("branching comparison graph")

    order = []
    visited = set()
    for v in range(n):
        if len(adj[v]) != 1 or v in visited:
            continue
        while v not in visited:
            visited.add(v)
            step = next(((k, u) for k, u in adj[v] if u not in visited), None)
            if step is None:
                break
            k, v = step
            order.append(k)
    if len(order) != len(edges):
        raise ValueError("cyclic comparison graph")
    return order


def diagnose(panel, flags, *, faults, erased=(), max_work):
    """Return every compatible zero-based transition. See SNAPSHOT_PANEL.md."""
    if type(panel) is not Panel:
        raise ValueError("expected a panel")
    _validate(panel.history, ())
    n = len(panel.history)
    order = _ordered_edges(n, panel.edges)
    if (type(flags) is not tuple or len(flags) != len(order)
            or type(faults) is not int or faults < 0
            or type(erased) is not tuple
            or any(type(i) is not int or not 0 <= i < n for i in erased)
            or len(set(erased)) != len(erased)):
        raise ValueError("invalid response or failure budget")
    if type(max_work) is not int or max_work < (n-1)*(1+len(order)):
        raise ValueError("diagnostic allowance exceeded")
    missing = set(erased)
    for (a, z), flag in zip(panel.edges, flags):
        if a in missing or z in missing:
            if flag is not None:
                raise ValueError("expected None at erased endpoint")
        elif type(flag) is not bool:
            raise ValueError("expected boolean for surviving comparison")

    possible = []
    for i in range(n-1):
        # A mismatch requires an incident fault. Take the first edge of
        # each remaining mismatch path, then skip its neighbor.
        matched = set()
        for k in order:
            a, z = panel.edges[k]
            if (flags[k] is not None and flags[k] != (a <= i < z)
                    and a not in matched and z not in matched):
                matched.update((a, z))
        if len(matched) <= 2*faults:
            possible.append(i)
    return tuple(possible)

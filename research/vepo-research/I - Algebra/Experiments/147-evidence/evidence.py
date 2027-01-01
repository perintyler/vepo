"""Syntactic algebra for universal snapshot-comparison certificates."""

from functools import lru_cache

from consortium import Groups


def partition(k, edges):
    if type(k) is not int or k < 1:
        raise ValueError("expected at least one author")
    g = Groups(k)
    for a, b in edges:
        if not 0 <= a < k or not 0 <= b < k:
            raise ValueError("author")
        g.join(a, b)
    labels = {}
    return tuple(labels.setdefault(g.root(i), i) for i in range(k))


@lru_cache(maxsize=4096)
def join(a, b):
    if len(a) != len(b):
        raise ValueError("author count")
    return partition(len(a), ((i, j) for p in (a, b) for i, j in enumerate(p)))


def full(p):
    return not any(p)


def _guard(b, q):
    return (b,) if full(b) and full(q) else (b, q)


def letter(k, n, reset, edges):
    """Keys range from 0 to n-1. A reset precedes the new comparisons."""
    reset = set(reset)
    if n < 0 or not reset <= set(range(n)):
        raise ValueError("key")
    p = partition(k, edges)
    d = tuple(range(k))
    return tuple(_guard(d, p) if i in reset else (p,) for i in range(n))


def then(left, right):
    """Compose canonical summaries on the same alphabet. None is failure."""
    if left is None or right is None:
        return None
    out = []
    for a, b in zip(left, right, strict=True):
        m = join(a[-1], b[0])
        if len(a) == len(b) == 1:
            out.append((m,))
        elif len(a) == 1:
            out.append(_guard(m, b[1]))
        elif len(b) == 1:
            out.append(_guard(a[0], m))
        elif full(m):
            out.append(_guard(a[0], b[1]))
        else:
            return None
    return tuple(out)


def apply(state, block):
    if state is None or block is None:
        return None
    out = []
    for p, a in zip(state, block, strict=True):
        q = join(p, a[0])
        if len(a) == 2:
            if not full(q):
                return None
            q = a[1]
        out.append(q)
    return tuple(out)


def accepts(state):
    return state is not None and all(map(full, state))


def regular(block):
    """Does some block g satisfy f g f = f? For realizable blocks only."""
    return (block is None or then(block, block) is not None or
            not any(len(a) == 1 and not full(a[0]) for a in block))

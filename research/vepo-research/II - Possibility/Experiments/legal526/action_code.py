"""Compile a shared action code by projecting strict losses onto observed bits."""

from functools import cache

from guarded_reach import Diagram, digit
from spelling_cost import bits
from spelling_source import require


INPUTS = (0, 15, 27, 31, 32, 33, 35, 43, 52, 55, 57, 61, 63, 66, 68)
RADICES = {7: 2, 10: 3, 11: 2}


def allowed(active, contexts, work):
    """Bit x of each plane means that action is safe at observation x."""
    dag = Diagram(active.bit_length())
    width = 1 << len(INPUTS)
    ones = (1 << width) - 1
    patterns = {i+1: ones // ((1 << (1 << j)) + 1) << (1 << j)
                for j, i in enumerate(INPUTS)}
    safe = {n: [ones] * k for n, k in RADICES.items()}

    @cache
    def project(q):
        if q < 2:
            return ones * q
        work.charge("planes", 1, 40000)
        i, lo, hi = dag.nodes[q]
        a, b = project(lo), project(hi)
        if i in patterns:
            return a ^ ((a ^ b) & patterns[i])
        return a | b

    def positive(cols, a, b):
        terms = [(i.bit_length(), u-v) for i, u, v in zip(cols, a, b) if i and u != v]

        @cache
        def rec(k, c):
            work.charge("threshold", 1, 400000)
            if k == len(terms):
                return int(c > 0)
            j, v = terms[k]
            return dag.make(j, rec(k+1, c), rec(k+1, c+v))

        q = rec(0, a[0]-b[0])
        rec.cache_clear()
        return q

    for t, _, f, choices in contexts:
        if len(choices) == 1:
            continue
        require(len(choices) == RADICES[t.n])
        root = 0
        for x, free in f.cubes:
            root = dag.apply(root, dag.cube(active ^ free, x), True)
        for i, a in enumerate(choices):
            for b in choices:
                if a != b:
                    bad = dag.apply(root, positive(f.cols, a, b))
                    safe[t.n][i] &= ~project(bad)
    work["bdd"] = len(dag.nodes)
    work["apply"] = len(dag.ops)
    project.cache_clear()
    return safe


def encoder(active, contexts, work):
    """Emit an ordered decision DAG with literals in physical bit numbering."""
    planes = allowed(active, contexts, work)
    nodes = []
    unique = {}

    def rec(rows, depth):
        work.charge("code", 1, 400000)
        size = 1 << depth
        for k, row in enumerate(rows):
            if row.bit_count() == size:
                return ~k
        require(depth > 0)
        half = size // 2
        lo = rec([r & ((1 << half)-1) for r in rows], depth-1)
        hi = rec([r >> half for r in rows], depth-1)
        if lo == hi:
            return lo
        key = INPUTS[depth-1], lo, hi
        if key not in unique:
            unique[key] = len(nodes)
            nodes.append(key)
        return unique[key]

    roots = [rec(planes[n], len(INPUTS)) for n in RADICES]
    return roots, nodes, planes


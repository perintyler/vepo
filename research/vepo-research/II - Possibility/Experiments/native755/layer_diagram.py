"""Two exact cost layers over integer edge-valued decision diagrams."""

from migration_check import require
from nearest_index import Memo
from ordinal_diagram import Diagram, ONE, ZERO, scale


def low_mass(total, left, right, work):
    """Recover left times the common external product, truncated after degree one."""
    a, b = total
    x, y = left
    s, t = x+right[0], y+right[1]
    if s:
        c, r = divmod(a, s)
        require(not r)
        e, r = divmod(b-c*t, s)
        require(not r and e >= 0)
        return x*c, y*c+x*e
    # Nonnegative counts imply both constant terms vanish. The linear
    # coefficient of the external product can never affect this split.
    work.charge("singular", 1)
    require(not a and t > 0)
    c, r = divmod(b, t)
    require(not r)
    return 0, y*c


def compile_layers(rows, seq, visible, prices, work):
    """Minimize hidden fees, retaining each visible output in its cheapest layer."""
    dd = Diagram(work)
    dd.memo = Memo()
    trace = []

    def mul(a, b):
        return dd.apply(True, a, b)

    def add(a, b):
        return dd.apply(False, a, b)

    def neg(a):
        return add(ONE, scale(-1, a))

    def either(a, b):
        if a == b or b == ZERO:
            return a
        if a == ZERO:
            return b
        if ONE in (a, b):
            return ONE
        return neg(mul(neg(a), neg(b)))

    def convolve(a, b):
        return mul(a[0], b[0]), add(mul(a[0], b[1]), mul(a[1], b[0]))

    def product(parts):
        layer = sorted(parts)
        while len(layer) > 1:
            layer = [convolve(layer[j], layer[j+1]) if j+1 < len(layer) else layer[j]
                     for j in range(0, len(layer), 2)]
        return layer[0] if layer else (ONE, ZERO)

    pos = {i: j for j, i in enumerate(seq)}
    buckets = [[] for _ in range(len(seq)+1)]

    def put(x, y):
        work.charge("factors", 1, 2000000)
        level = min(dd.nodes[x[1]][0], dd.nodes[y[1]][0], len(seq))
        buckets[level].append((x, y))

    for row in sorted(map(sorted, rows)):
        require(row)
        z = ZERO
        for i in sorted(row, key=lambda t: -pos[abs(t)]):
            k = pos[abs(i)]
            z = dd.mk(k, z, ONE) if i > 0 else dd.mk(k, ONE, z)
        put(z, ZERO)

    def branch(k, side, fee):
        x, y = product((dd.branch(f, k, side), dd.branch(g, k, side)) for f, g in buckets[k])
        if fee == 0:
            return x, y
        return (ZERO, x) if fee == 1 else (ZERO, ZERO)

    for k, i in enumerate(seq):
        work["step"] = k
        if i in visible and "projected" not in work:
            work["projected"] = work["nodes"]
        left, right = branch(k, 0, prices[-i]), branch(k, 1, prices[i])
        trace.append((i, left, right))
        if i in visible:
            put(add(left[0], right[0]), add(left[1], right[1]))
        else:
            # In the hidden phase these are disjoint Boolean indicators.
            # A zero-cost witness rules out the same output in layer one.
            low = either(left[0], right[0])
            put(low, mul(neg(low), either(left[1], right[1])))
    x, y = product(buckets[-1])
    require(x[1] == y[1] == 0 and x[0] > 0 and y[0] >= 0)
    work["memo"] = len(dd.memo)
    return (x[0], y[0]), trace, dd.nodes

"""Compile and verify small decision trees using only observations available so far."""

from caller_support import advice, differences, schedule, supports
from migration_check import require
from order_blocks import Work
from products import bits


def table(relation, bit, support, work):
    """Project all paths to packed (input signature, output) pairs."""
    graph, start = relation
    keys = (bit, *bits(support))
    require(not bit & support)
    if len(keys) > 15:
        raise OverflowError("decoder support")
    width = 1 << len(keys)
    shift = {t: 1 << j for j, t in enumerate(keys)}
    columns = [1]
    words = 0
    for i, arcs in graph[1:]:
        row = 0
        work.charge("projection", len(arcs))
        for flag, take, child in arcs:
            offset = flag*shift.get(i, 0) + (take*width if bit == i else 0)
            row |= columns[child] << offset
        size = (row.bit_length()+63)//64
        words += size
        if words > 2000000:
            raise OverflowError("decoder table")
        work.charge("lanes", size)
        columns.append(row)
    zero = columns[start] & ((1 << width)-1)
    one = columns[start] >> width
    require(not zero & one and one.bit_length() <= width)
    work.charge("examples", (zero | one).bit_count())
    return keys, zero, one


class Tests:
    def __init__(self):
        self.nodes = [(), ()]
        self.index = {}

    def gate(self, bit, lo, hi):
        if lo == hi:
            return lo
        key = bit, lo, hi
        if key not in self.index:
            if len(self.nodes) >= 150000:
                raise OverflowError("decoder gates")
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def evaluate(self, root, value):
        while root >= 2:
            bit, lo, hi = self.nodes[root]
            root = hi if bit & value else lo
        return root

    def compile(self, keys, zero, one, work):
        """Try increasing extra depths. Memoize success and largest failed depth."""
        width = 1 << len(keys)
        full = (1 << width)-1
        # Alternating runs of zeros and ones in the binary counter.
        columns = {b: (full // ((1 << (1 << j))+1)) << (1 << j)
                   for j, b in enumerate(keys)}
        failed = {}
        solved = {}

        def remember(cache, rows, result):
            if rows not in cache:
                work.charge("memo", 1, 200000)
                work.charge("words", (rows.bit_length()+63)//64, 2000000)
            cache[rows] = result

        def search(rows, depth):
            if not rows & one:
                return 0
            if not rows & zero:
                return 1
            if not depth or failed.get(rows, 0) >= depth:
                return None
            if rows in solved and solved[rows][0] <= depth:
                return solved[rows][1]
            work.charge("branch", len(keys))
            choices = []
            a, b = rows & zero, rows & one
            m, n = a.bit_count(), b.bit_count()
            for bit in keys[1:]:
                mask = columns[bit]
                x, y = (a & mask).bit_count(), (b & mask).bit_count()
                if 0 < x+y < m+n:
                    choices.append((max(x*y, (m-x)*(n-y)), bit))
            for _, bit in sorted(choices):
                mask = columns[bit]
                lo = search(rows & ~mask, depth-1)
                if lo is None:
                    continue
                hi = search(rows & mask, depth-1)
                if hi is not None:
                    root = self.gate(bit, lo, hi)
                    remember(solved, rows, (depth, root))
                    return root
            remember(failed, rows, depth)
            return None

        current = keys[0]
        column = columns[current]
        rows = zero | one
        for depth in range(len(keys)):
            lo = search(rows & ~column, depth)
            if lo is None:
                continue
            hi = search(rows & column, depth)
            if hi is not None:
                root = self.gate(current, lo, hi)
                for flag in bits(rows):
                    index = flag.bit_length()-1
                    value = sum(t for j, t in enumerate(keys) if index >> j & 1)
                    require(self.evaluate(root, value) == bool(one & flag))
                return depth, root
        raise ValueError("projected signatures disagree")


class Decoder:
    """Input and output masks use the common caller partition."""

    def __init__(self, source, target, relation):
        self.source = source
        self.target = target
        self.work = Work()
        links = differences(relation, source.order, self.work)
        self.seed = advice(links, self.work)
        self.order = tuple(schedule(links, self.seed, self.work))
        self.support = supports(links, self.seed, self.order, self.work)
        self.tests = Tests()
        self.roots = {}
        self.depths = {}
        for i in self.order:
            data = table(relation, i, self.support[i], self.work)
            depth, root = self.tests.compile(*data, self.work)
            self.depths[i] = depth
            self.roots[i] = root
        self.work["gates"] = len(self.tests.nodes)-2

    def translate(self, value):
        # A projected table has arbitrary behavior off the legal frontier.
        self.source.rank(value)
        visible = self.seed
        result = 0
        for bit in self.order:
            visible |= bit
            result |= bit*self.tests.evaluate(self.roots[bit], value & visible)
        self.target.rank(result)
        return result

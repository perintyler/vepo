"""Integer edge-valued diagrams for directed distances between order ideals."""

from collections import Counter

from products import bits


# A reference is (additive offset, node). Terminals are zero and forbidden.
ZERO = (0, 0)
FORBIDDEN = (0, 1)


def shift(ref, delta):
    cost, node = ref
    return ref if node == 1 else (cost + delta, node)


def inverse(pred):
    return {b: sum(j for j, row in pred.items() if row & b) for b in pred}


def component(graph, mask):
    seen = todo = mask & -mask
    while todo:
        bit = todo & -todo
        new = graph[bit] & mask & ~seen
        todo = (todo ^ bit) | new
        seen |= new
    return seen


def layout(pred, succ):
    upper = {b: sum(j for j in bits(m) if not pred[j] & m) for b, m in succ.items()}
    lower = inverse(upper)
    graph = {b: upper[b] | lower[b] for b in pred}

    def split(mask):
        if not mask:
            return []
        part = component(graph, mask)
        if part != mask:
            return split(part) + split(mask ^ part)
        hub = max(bits(part), key=lambda b: (graph[b] & part).bit_count())
        return [hub] + split(part ^ hub)

    return upper, lower, split(sum(pred))


class Costs:
    """Each test reads the two versions of a group together, source bit first."""

    def __init__(self, pred, work):
        self.work = work
        self.size = len(pred)
        self.succ = inverse(pred)
        upper, lower, self.order = layout(pred, self.succ)
        self.position = {b: i for i, b in enumerate(self.order)}
        self.level = [self.size] * 2
        self.edges = [None, None]
        self.maximum = [0, 0]
        self.unique = {}
        self.entries = 0
        self.direct = self._direct(upper, lower)

    def _charge(self):
        self.work.charge("computed", 1, 4_000_000)
        self.entries += 1
        if self.entries > 400_000:
            raise OverflowError("diagram computation limit")

    def _make(self, i, refs):
        if refs[0] == refs[1] == refs[2] == refs[3]:
            return refs[0]
        bias = min(cost for cost, node in refs if node != 1)
        edges = tuple(shift(ref, -bias) for ref in refs)
        key = i, edges
        if key not in self.unique:
            if len(self.edges) >= 175_000:
                raise OverflowError("diagram node limit")
            self.work.charge("nodes", 1, 175_000)
            self.unique[key] = len(self.edges)
            self.edges.append(edges)
            self.level.append(i)
            self.maximum.append(max(c + self.maximum[t] for c, t in edges if t != 1))
        return bias, self.unique[key]

    def _cube(self, tests, value):
        for b in sorted(tests, key=self.position.get, reverse=True):
            refs = [value if tests[b] & (1 << j) else ZERO for j in range(4)]
            value = self._make(self.position[b], refs)
        return value

    def _child(self, node, i, j):
        return self.edges[node][j] if self.level[node] == i else (0, node)

    def _add(self, left, right):
        memo = {}

        def visit(a, b):
            if a == 1 or b == 1:
                return FORBIDDEN
            if not a or not b:
                return 0, a | b
            if (a, b) not in memo:
                self._charge()
                i = min(self.level[a], self.level[b])
                refs = []
                for j in range(4):
                    x, t = self._child(a, i, j)
                    y, u = self._child(b, i, j)
                    refs.append(shift(visit(t, u), x + y))
                memo[a, b] = self._make(i, refs)
            return memo[a, b]

        result = shift(visit(left[1], right[1]), left[0] + right[0])
        memo.clear()
        return result

    def _direct(self, upper, lower):
        # Tests are subsets of 00, 01, 10, 11 in that order. Pay one
        # for each wrong maximal target one and minimal target zero.
        terms = []
        for b in self.order:
            terms.append(self._cube({b: 2, **{j: 5 for j in bits(upper[b])}}, (1, 0)))
            terms.append(self._cube({b: 4, **{j: 10 for j in bits(lower[b])}}, (1, 0)))
            for j in bits(upper[b]):
                terms.append(self._cube({j: 12, b: 3}, FORBIDDEN))
                terms.append(self._cube({j: 10, b: 5}, FORBIDDEN))
        result = ZERO
        for term in sorted(terms, key=lambda ref: self.level[ref[1]], reverse=True):
            result = self._add(result, term)
        return result

    def relax(self, current, suffix, mask, value, fee):
        """Compete with paying fee, overwriting source bits and taking suffix."""
        memo = {}
        last = max(self.position[b] for b in bits(mask))

        def visit(a, b, delta):
            # Keep the first operand's domain. The normalized second operand
            # is nonnegative before adding its relative offset.
            if a == 1 or b == 1 or self.maximum[a] <= delta:
                return 0, a
            i = min(self.level[a], self.level[b])
            if i > last and a == b:
                return min(delta, 0), a
            key = a, b, delta
            if key not in memo:
                self._charge()
                refs = []
                for j in range(4):
                    q = 2 * value + (j & 1) if self.order[i] & mask else j
                    x, t = self._child(a, i, j)
                    y, u = self._child(b, i, q)
                    refs.append(shift(visit(t, u, delta + y - x), x))
                memo[key] = self._make(i, refs)
            return memo[key]

        root = visit(current[1], suffix[1], fee + suffix[0] - current[0])
        memo.clear()
        return shift(root, current[0])

    def close(self, root, actions):
        for _ in range(self.size + 3):
            previous = root
            for action in actions:
                root = self.relax(root, root, *action)
            if root == previous:
                return root
        raise ArithmeticError("distance iteration failed to stabilize")

    def distances(self, pred):
        # A chain can write at most one correct frontier bit. Delay its
        # effect until the final direct fixes.
        actions = []
        for value, table in enumerate((self.succ, pred)):
            for b, row in table.items():
                if any(row & ~(j | pred[j] | self.succ[j]) for j in bits(row)):
                    actions.append((b | row, value, 1))
        actions.sort(key=lambda item: -item[0].bit_count())
        return self.close(self.direct, actions)

    def joint(self, roots, flag=0, branch=False):
        """Count simultaneous distances and nonempty source/target flags.

        In branch mode the second root uses an empty source on every path.
        Explicitly advance skipped levels to retain their multiplicities.
        """
        current = Counter({(False, False, tuple(roots)): 1})
        for i, bit in enumerate(self.order):
            following = Counter()
            for (x, y, refs), count in current.items():
                self.work.charge("propagation", 4)
                for j in range(4):
                    path = []
                    for k, (cost, node) in enumerate(refs):
                        q = j & 1 if branch and k == 1 else j
                        path.append(shift(self._child(node, i, q), cost))
                    if FORBIDDEN in path:
                        continue
                    key = (x or bool(bit & flag and j & 2),
                           y or bool(bit & flag and j & 1), tuple(path))
                    following[key] += count
                    if len(following) + len(current) > 250_000:
                        raise OverflowError("joint cost table limit")
            current = following
        return {(x, y, tuple(cost for cost, _ in refs)): n
                for (x, y, refs), n in current.items()}

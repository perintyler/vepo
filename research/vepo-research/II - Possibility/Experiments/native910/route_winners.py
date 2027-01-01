"""Minimize an additive occurrence price and unrank tied observations exactly."""

from collections import Counter

from effect_spectrum import Budget
from migration_check import require
from route_address import realize
from route_priced import Dual


class Table:
    """Each degree holds (minimum price, winners, at lower, at upper, at both).

    A label of directional distances a,b at a gate of width W spans [a,W-b].
    Only the final padded intervals claim to describe physical distances.
    """

    def __init__(self, index, chunks, prices, origin, w):
        require(len(prices) == len(chunks))
        require(all(type(p) is int and p.bit_length() <= 1024 for p in prices))
        origin = frozenset(origin)
        require(all((type(j) is int and 0 <= j < len(chunks) for j in origin)))
        c, e = index.circuits
        z = index.forward
        constant = 0
        cost = Counter()
        default = index.donor ^ set(origin)
        for j, price in enumerate(prices):
            if j in z.signs:
                t = z.signs[j]
                cost[-t if j in default else t] += price
            elif (j in default) != (j in z.on):
                constant += price
        self.work = w
        self.pool = {}
        self.values = [[(0, 1, 1, 1, 1)]]
        self.trace = {}
        # Map each labelled proof to an arithmetic gate and its price offset.
        A = {0: (0, 0)}
        for p in c.live:
            w.charge("walk", 1)
            op, x, y, f = c.proofs[p]
            _, u, v, g = e.proofs[p]
            a, i = A[x.proof]
            if op == "lit":
                require(f == x.shift and g == u.shift)
                A[p] = (a, i + cost[y])
                continue
            b, j = A[y.proof]
            if op == "mul":
                require(f == x.shift + y.shift and g == u.shift + v.shift)
                A[p] = (self.times(a, b), i + j)
            else:
                alpha, beta = (x.shift - f, u.shift - g)
                gamma, delta = (y.shift - f, v.shift - g)
                require(min(alpha, beta, gamma, delta) >= 0)
                wa = self.width(a) + alpha + beta
                wb = self.width(b) + gamma + delta
                W = max(wa, wb)
                first = self.pad(a, W - wa)
                last = self.pad(b, W - wb)
                fee = min(i, j)
                left, right = (first, alpha, i - fee), (last, gamma, j - fee)
                A[p] = (self.gate(("plus", W, *sorted([left, right])), W), fee)
                # Restore proof order even when equal arithmetic keys commute.
                self.trace[p] = (left, right)
        a, i = A[c.root.proof]
        W = index.distance - self.width(a) - c.root.shift - e.root.shift
        require(W >= 0)
        self.root = a
        self.answers = A
        self.degree = index.bounds[0] - c.root.shift
        # Extra band width admits every interval intersecting [low, high] once.
        self.output = self.pad(a, W + sum(index.bounds) - index.distance)
        self.fee = i + constant
        self.result = None
        if 0 <= self.degree <= self.width(self.output):
            row = self.values[self.output][self.degree]
            if row:
                self.result = (row[0] + self.fee, *row[1:])

    def width(self, i):
        return len(self.values[i]) - 1

    def times(self, x, y):
        if not x or not y:
            return x or y
        return self.gate(("mul", min(x, y), max(x, y)), self.width(x) + self.width(y))

    def pad(self, x, k):
        if k == 0:
            return x
        require(k > 0)
        return self.times(x, self.gate(("slack", k), k))

    def gate(self, key, W):
        if key in self.pool:
            return self.pool[key]
        w = self.work
        w.charge("gates", 1, 160000)
        w.charge("cells", W + 1, 2000000)
        if W > 8192:
            raise OverflowError("degree")
        op = key[0]
        out = [None] * (W + 1)
        if op == "slack":
            for i in range(W + 1):
                out[i] = (0, 1, int(i == 0), int(i == W), 0)
        elif op == "mul":
            X, Y = (self.values[key[1]], self.values[key[2]])
            w.charge("pairs", len(X) * len(Y))
            for i, x in enumerate(X):
                if x is None:
                    continue
                p, n, lower, h, b = x
                for j, y in enumerate(Y):
                    if y is None:
                        continue
                    q, m, u, v, c = y
                    k = i + j
                    z = out[k]
                    price = p + q
                    if z and price > z[0]:
                        continue
                    # Canonical split chooses the least possible left degree.
                    # Left at lower OR right at upper, with intersection counted once.
                    count = lower * m + (n - lower) * v
                    if not count:
                        continue
                    if not z or price < z[0]:
                        out[k] = (price, count, lower * u, h * v, b * c)
                    else:
                        out[k] = (price, z[1] + count, z[2] + lower * u, z[3] + h * v, z[4] + b * c)
        else:
            for g, start, fee in key[2:]:
                w.charge("sums", len(self.values[g]))
                for i, x in enumerate(self.values[g], start):
                    if x is None:
                        continue
                    z = out[i]
                    price = x[0] + fee
                    if not z or price < z[0]:
                        out[i] = (price, *x[1:])
                    elif price == z[0]:
                        out[i] = (price, *(k + j for k, j in zip(x[1:], z[1:])))
        require(out[0] and out[-1])
        if any((n.bit_length() > 8192 for x in out if x for n in x)):
            raise OverflowError("bits")
        self.pool[key] = len(self.values)
        self.values.append(out)
        return len(self.values) - 1


def flags(z):
    """Winner counts in order neither, lower only, upper only, both."""
    _, n, low, high, both = z
    return n - low - high + both, low - both, high - both, both


def choose(index, T, rank, out):
    """Decode in logical operand order, verifying both directional costs."""
    w = out.setdefault("choose", Budget())
    c, e = index.circuits

    def split(X, Y, d, f, k, z):
        for i in range(max(0, d - len(Y) + 1), min(len(X), d + 1)):
            w.charge("split", 1)
            x, y = (X[i], Y[d - i])
            if not x or not y or x[0] + y[0] != z[0]:
                continue
            for u, n in enumerate(flags(x)):
                if not n:
                    continue
                for v, m in enumerate(flags(y)):
                    w.charge("pair", 1)
                    if u & v != f or not (u & 1 or v & 2):
                        continue
                    if k < n * m:
                        return ((i, u, k // m), (d - i, v, k % m))
                    k -= n * m
        raise ValueError("missing split")

    def unpad(a, g, d, f, k):
        extra = T.width(g) - T.width(a)
        if not extra:
            require(a == g)
            return (d, f, k)
        x = T.values[a]
        y = T.values[T.pool["slack", extra]]
        return split(x, y, d, f, k, T.values[g][d])[0]

    if T.result is None or type(rank) is not int or (not 0 <= rank < T.result[1]):
        raise ValueError("rank")
    q = rank
    for flag, n in enumerate(flags(T.result)):
        if q < n:
            break
        q -= n
    todo = [(c.root, e.root, *unpad(T.root, T.output, T.degree, flag, q))]
    signs = set()
    paid = [0, 0]
    while todo:
        w.charge("visit", 1)
        left_edge, right_edge, d, f, k = todo.pop()
        p = left_edge.proof
        a, _ = T.answers[p]
        z = T.values[a][d]
        require(0 <= k < flags(z)[f])
        paid[0] += left_edge.shift
        paid[1] += right_edge.shift
        if p == 0:
            require((d, f, k) == (0, 3, 0))
            continue
        op, x, y, left = c.proofs[p]
        _, u, v, right = e.proofs[p]
        paid[0] -= left
        paid[1] -= right
        if op == "lit":
            require(y not in signs and -y not in signs)
            signs.add(y)
            todo.append((x, u, d, f, k))
        elif op == "mul":
            X, Y = [T.values[T.answers[b.proof][0]] for b in (x, y)]
            first, last = split(X, Y, d, f, k, z)
            todo.extend([(x, u, *first), (y, v, *last)])
        else:
            for (g, start, fee), i, j in zip(T.trace[p], [x, y], [u, v]):
                if not 0 <= d - start <= T.width(g):
                    continue
                row = T.values[g][d - start]
                if row is None or row[0] + fee != z[0]:
                    continue
                n = flags(row)[f]
                if k < n:
                    todo.append((i, j, *unpad(T.answers[i.proof][0], g, d - start, f, k)))
                    break
                k -= n
            else:
                raise ValueError("missing add")
    active = index.donor ^ index.forward._expand(signs)
    index.accept(active, w)
    require(all((x <= y for x, y in zip(paid, index.bounds))))
    require(sum(paid) <= index.distance)
    out.update(rank=rank, active=sorted(active), lo=paid[0], hi=index.distance - paid[1])
    return frozenset(active)


def select_winner(start, end, rows, chunks, low, high, rank, out, objective):
    """Return a physical witness of a minimum-price occurrence vector."""
    require(objective in ("changed", "size", "occurrences"))
    index = Dual(start, end, rows, chunks, low, high, out)
    origin = set() if objective == "size" else index.donor
    prices = [1 if objective == "occurrences" else n for _, _, n in chunks]
    table = Table(index, chunks, prices, origin, out.setdefault("pricing", Budget()))
    out.update(rank_order="tight-v1", optima=0)
    if table.result is None:
        return None
    price, count = table.result[:2]
    out.update(price=price, optima=count)
    active = choose(index, table, count // 2 if rank is None else rank, out)
    require(sum(prices[j] for j in active ^ origin) == price)
    del table
    return realize(start, end, rows, chunks, low, high, index.order, index.rep,
                   active, out["lo"], out["hi"], out)

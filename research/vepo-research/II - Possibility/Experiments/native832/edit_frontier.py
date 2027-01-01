"""Exact efficient (changed occurrences, additive bill) pairs at a fixed distance."""

from collections import defaultdict
from math import gcd
from typing import NamedTuple

from effect_consensus import bounded
from frontier_price import Relaxation, reachable
from migration_check import require


class Point(NamedTuple):
    edits: int
    bill: int
    count: int
    changes: frozenset


class Search(Relaxation):
    """Combine same-degree skylines within an inclusive bound on P*k + Q*b."""

    def put(self, table, k, score, count, mask):
        old = table.get(k)
        if old is None:
            self.work.charge("cells", 1, 2000000)
            if not self.work["cells"] % 4096:
                self.work.charge("memo", 128)
        if old is None or score < old[0]:
            table[k] = score, bounded(count), mask
        elif score == old[0]:
            table[k] = score, bounded(count+old[1]), old[2]

    def prune(self, data, kind="keep"):
        result = {}
        for degree, table in data.items():
            if not table:
                continue
            self.work.charge("sort", len(table)*len(table).bit_length())
            row = result[degree] = []
            for k in sorted(table):
                score, n, mask = table[k]
                # Compare Q*b, since the combined score can increase along the frontier.
                if not row or row[-1][1]-self.p*row[-1][0] > score-self.p*k:
                    self.work.charge(kind, 1, 2000000)
                    row.append((k, score, n, mask))
            self.work.charge("resort", len(row)*len(row).bit_length())
            row.sort(key=lambda r: r[1])
            self.work["width"] = max(self.work["width"], len(row))
        return result

    def extend(self, data, table, shift, bits, ceiling):
        size, value = self.cost(bits)
        for i, row in table.items():
            degree = i+shift
            cap = ceiling+self.price*degree-value
            self.work.charge("extend", len(row))
            for k, score, n, mask in row:
                if score > cap:
                    break
                self.put(data[degree], k+size, score+value, n, mask | bits)

    def power(self, unit, items, step, slack):
        partial, floor = unit, 0
        for a, b in items:
            data = defaultdict(dict)
            floor += min(self.cost(a)[1], self.cost(b)[1]-self.price*step)
            self.extend(data, partial, 0, a, floor+slack)
            self.extend(data, partial, step, b, floor+slack)
            partial = self.prune(data, "internal")
        return partial

    def multiply(self, left, right, ceiling):
        data = defaultdict(dict)
        self.work.charge("degrees", len(left)*len(right))
        for i, a in left.items():
            for j, b in right.items():
                cap = ceiling+self.price*(i+j)
                if a[0][1]+b[0][1] > cap:
                    continue
                row = data[i+j]
                self.work.charge("pairs", len(a)*len(b))
                for k, score, n, mask in a:
                    if score+b[0][1] > cap:
                        break
                    for size, value, m, bits in b:
                        if score+value > cap:
                            break
                        old = row.get(k+size)
                        if old is None or score+value <= old[0]:
                            self.put(row, k+size, score+value, n*m, mask | bits)
        return self.prune(data)

    def under(self, cap):
        self.work.charge("attempts", 1)
        if cap < self.lower:
            return []
        offers = self.allowances(cap-self.lower)
        uses = self.uses.copy()
        tables = {0: {0: [(0, 0, 1, 0)]}}
        for p in self.order:
            op, x, y = self.index.nodes[p]
            if p in offers:
                self.work.charge("livepass", 1)
                if not self.work["livepass"] % 128:
                    self.work.charge("memo", 128)
                ceiling = self.inside[p][0]+offers[p]
                if op == "power":
                    tables[p] = self.power(tables[0], x, y, offers[p])
                elif op == "add":
                    data = defaultdict(dict)
                    for edge in (x, y):
                        self.extend(data, tables.get(edge.proof, {}), edge.shift, edge.bits, ceiling)
                    tables[p] = self.prune(data)
                else:
                    require(not (x.shift or y.shift or x.bits or y.bits))
                    tables[p] = self.multiply(tables[x.proof], tables[y.proof], ceiling)
            if op != "power":
                for edge in (x, y):
                    uses[edge.proof] -= 1
                    if edge.proof and not uses[edge.proof]:
                        tables.pop(edge.proof, None)

        root = self.index.root
        result = []
        for k, score, n, mask in tables[root.proof].get(self.distance-root.shift, ()):
            self.work.charge("expand", self.index.size)
            changes = self.index.expand(mask | root.bits)
            size, value = k+self.offset[0], score+self.offset[1]
            require(size == len(changes) and value == sum(self.weights[j] for j in changes) <= cap)
            bill, rem = divmod(value-self.p*size, self.q)
            require(rem == 0)
            result.append(Point(size, bill, n, changes))
        return sorted(result)

    def endpoint(self):
        full = sum(max(0, v) for v in self.weights)
        for step in (0, 32, 128, 512, 2048, 8192, max(0, full-self.lower)):
            self.work.charge("end", 1)
            rows = self.under(min(self.lower+step, full))
            if rows:
                return rows[0 if self.p else -1]
            if self.lower+step >= full:
                break
        return None


def frontier(index, distance, bills, work):
    """Return one witness and the exact visible multiplicity per efficient pair."""
    require(type(distance) is int and distance >= 0)
    require(len(bills) == index.size and all(type(v) is int for v in bills))
    premium = bounded(sum(map(abs, bills))+1)
    if index.root is None:
        return []
    graph = reachable(index, work)

    def search(p, q):
        return Search(index, distance, bills, work, p, q, graph)

    first = search(premium, 1).endpoint()
    if first is None:
        return []
    last = search(0, 1).endpoint()
    require(last is not None and (first[:3] == last[:3] or
            first.edits < last.edits and first.bill > last.bill))
    known = {r.edits: r for r in (first, last)}
    stack = [(first, last)]
    while stack:
        a, b = stack.pop()
        x, y = a[:2]
        u, v = b[:2]
        if u-x <= 1 or y-v <= 1:
            continue
        g = gcd(y-v, u-x)
        p, q = (y-v)//g, (u-x)//g
        work.charge("chords", 1)
        query = search(p, q)
        chord = p*x+q*y
        # An early probe can split the gap. Only the strict interior corner
        # certifies all remaining possibilities when the chord yields no split.
        trials = [("chord", chord), ("corner", p*(u-1)+q*(y-1))]
        if query.lower+128*q < chord:
            trials.insert(0, ("early", query.lower+128*q))
        for name, limit in trials:
            work.charge(name, 1)
            data = query.under(limit)
            rows = [r for r in data if x < r.edits < u]
            if name != "early":
                require(all(any(r[:3] == end[:3] for r in data) for end in (a, b)))
            for r in rows:
                require(r.edits not in known and v < r.bill < y)
                known[r.edits] = r
            if rows:
                if name != "corner":
                    stack.extend(zip([a]+rows, rows+[b]))
                break
    return sorted(known.values())


def supported(rows):
    """Indices on the lower convex chain, including collinear ties."""
    chain = []
    for i, point in enumerate(rows):
        k, b = point[:2]
        while len(chain) >= 2:
            x, y = rows[chain[-2]][:2]
            r, s = rows[chain[-1]][:2]
            if (s-y)*(k-r) <= (b-s)*(r-x):
                break
            chain.pop()
        chain.append(i)
    return set(chain)

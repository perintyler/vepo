"""Shared arithmetic values and separate labelled derivations of visible edits."""

from typing import NamedTuple

from migration_check import require


class Edge(NamedTuple):
    gate: int
    shift: int
    proof: int

    def moved(self, amount):
        return Edge(self.gate, self.shift+amount, self.proof)


UNIT = Edge(0, 0, 0)


class Circuit:
    """Edge shifts give minimum cost. Gate zero has polynomial 1."""

    def __init__(self, work):
        self.work = work
        self.proofs = [None]
        self.gates = [None]
        self.pool = {}

    def _gate(self, product, a, b):
        # Only arithmetic is commutative here. Never reorder the labelled arcs.
        if a > b:
            a, b = b, a
        key = product, a, b
        if key not in self.pool:
            self.work.charge("gates", 1, 160000)
            self.pool[key] = len(self.gates)
            self.gates.append(key)
        return self.pool[key]

    def _record(self, op, a, b, gate, fee):
        self.work.charge("proof", 1, 200000)
        self.proofs.append((op, a, b, fee))
        return Edge(gate, fee, len(self.proofs)-1)

    def label(self, a, sign):
        return self._record("lit", a, sign, a.gate, a.shift)

    def times(self, a, b):
        """Cartesian product on disjoint visible domains."""
        fee = a.shift + b.shift
        if fee > 8192:
            raise OverflowError("spectrum degree")
        if not a.proof:
            return b.moved(a.shift)
        if not b.proof:
            return a.moved(b.shift)
        gate = a.gate or b.gate
        if a.gate and b.gate:
            gate = self._gate(True, (a.gate, 0), (b.gate, 0))
        return self._record("mul", a, b, gate, fee)

    def plus(self, a, b):
        """Disjoint visible alternatives over one domain, counting both on ties."""
        fee = min(a.shift, b.shift)
        gate = self._gate(False, (a.gate, a.shift-fee), (b.gate, b.shift-fee))
        return self._record("add", a, b, gate, fee)

    def _allocate(self, length):
        if length > 8193:
            raise OverflowError("spectrum degree")
        self.work.charge("coefficients", length, 2000000)
        return [0]*length

    def _evaluate(self, gate):
        product, (left, u), (right, v) = self.gates[gate]
        x, y = self.values[left], self.values[right]
        if product:
            self.work.charge("pairs", len(x)*len(y))
            result = self._allocate(len(x)+len(y)-1)
            for i, a in enumerate(x):
                if a:
                    for j, b in enumerate(y):
                        result[i+j] += a*b
        else:
            self.work.charge("sums", len(x)+len(y))
            result = self._allocate(max(u+len(x), v+len(y)))
            for i, a in enumerate(x):
                result[i+u] = a
            for j, b in enumerate(y):
                result[j+v] += b
        if max(result).bit_length() > 8192:
            raise OverflowError("spectrum bits")
        require(result[0] and result[-1])
        return result

    def finish(self, root):
        """Only expand arithmetic gates contributing to the final polynomial."""
        self.root = root
        needed = set()
        stack = [root.gate]
        while stack:
            i = stack.pop()
            if i and i not in needed:
                needed.add(i)
                stack.extend(n for n, _ in self.gates[i][1:])
        self.values = {0: [1]}
        for i in sorted(needed):
            self.work.charge("live", 1)
            self.values[i] = self._evaluate(i)
        self.pool.clear()
        self.gates.clear()
        seen = set()
        stack = [root.proof]
        while stack:
            p = stack.pop()
            if p and p not in seen:
                seen.add(p)
                op, a, b, _ = self.proofs[p]
                stack.append(a.proof)
                if op != "lit":
                    stack.append(b.proof)
        self.live = sorted(seen)
        self.work["liveproof"] = len(seen)
        vector = self.values[root.gate]
        if root.shift+len(vector)-1 > 8192:
            raise OverflowError("spectrum degree")
        return {root.shift+i: n for i, n in enumerate(vector) if n}

    def _weight(self, edge, fee):
        row = self.values[edge.gate]
        k = fee-edge.shift
        return row[k] if 0 <= k < len(row) else 0

    def _blocks(self, a, b, fee, work):
        """Increasing left degree, then left rank, then right rank."""
        start = max(a.shift, fee-b.shift-len(self.values[b.gate])+1)
        stop = min(a.shift+len(self.values[a.gate]), fee-b.shift+1)
        for d in range(start, stop):
            work.charge("block", 1)
            left = self._weight(a, d)
            right = self._weight(b, fee-d)
            if left and right:
                yield d, left*right, right

    def select(self, distance, rank, work):
        stack = [(self.root, distance, rank)]
        signs = set()
        while stack:
            work.charge("select", 1)
            edge, fee, k = stack.pop()
            require(0 <= k < self._weight(edge, fee))
            if not edge.proof:
                continue
            op, a, b, base = self.proofs[edge.proof]
            total = fee-edge.shift+base
            if op == "lit":
                require(b not in signs and -b not in signs)
                signs.add(b)
                stack.append((a, total, k))
            elif op == "add":
                bound = self._weight(a, total)
                stack.append((a, total, k) if k < bound else (b, total, k-bound))
            else:
                for d, size, right in self._blocks(a, b, total, work):
                    if k < size:
                        stack.extend(((a, d, k//right), (b, total-d, k % right)))
                        break
                    k -= size
                else:
                    raise ValueError("missing product block")
        return signs

    def address(self, signs, work):
        """Find the unique accepting derivation and reconstruct its mixed radix rank."""
        found = {0: (0, 0)}

        def lookup(edge):
            if edge.proof in found:
                degree, rank = found[edge.proof]
                return degree+edge.shift, rank
            return None

        for p in self.live:
            work.charge("address", 1)
            op, a, b, base = self.proofs[p]
            x = lookup(a)
            if op == "lit":
                if x and b in signs:
                    found[p] = x[0]-base, x[1]
                continue
            y = lookup(b)
            if op == "add":
                require(not (x and y))
                if x:
                    found[p] = x[0]-base, x[1]
                if y:
                    found[p] = y[0]-base, y[1]+self._weight(a, y[0])
            elif x and y:
                total = x[0]+y[0]
                rank = 0
                for d, size, right in self._blocks(a, b, total, work):
                    if d == x[0]:
                        found[p] = total-base, rank+x[1]*right+y[1]
                        break
                    rank += size
                else:
                    raise ValueError("missing product block")
        answer = lookup(self.root)
        if answer is None:
            raise ValueError("infeasible output")
        return answer

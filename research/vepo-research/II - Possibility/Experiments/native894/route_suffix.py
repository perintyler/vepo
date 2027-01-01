"""Random access to balanced occurrence vectors in decision proof order."""

from collections import Counter
from itertools import accumulate

from effect_spectrum import Budget, EffectSpectrum, formula
from migration_check import require
from repair_rules import labels
from route_address import intersection, interval_order, pins, realize
from route_components import closure
from route_masks import Masks
from spectrum_circuit import Circuit


class Direction(EffectSpectrum):
    """Keep start-relative flags in both directions, flipping only the unary prices."""

    def __init__(self, start, end, rows, chunks, reverse, work):
        self.work = work
        raw, pay, flags = formula(start, pins(start), rows, {}, chunks, work)
        require(pay == set(start))
        simple, V, fixed, rep = closure(raw, pay | set(flags), work)
        self.signs = {j: rep[i] for i, j in flags.items() if i in rep}
        self.visible = set(map(abs, self.signs.values()))
        self.on = {j for i, j in flags.items() if i in fixed}
        cost = Counter()
        constant = 0
        for i in pay:
            s = -1 if reverse and start[i] != end[i] else 1
            if i in rep:
                cost[s * rep[i]] += 1
            else:
                require(i in fixed or -i in fixed)
                constant += int(s * i in fixed)
        self.circuit = Circuit(work)
        compiler = Masks(self.circuit, self.visible, cost)
        edge = compiler.solve(V, frozenset((tuple(sorted(c)) for c in simple)))
        require(edge is not None)
        del compiler
        self.counts = self.circuit.finish(edge.moved(constant))


def structure(c, p):
    op, a, b, _ = c.proofs[p]
    return (op, a.proof, b if op == "lit" else b.proof)


class SuffixIndex:
    """Align both proofs, including signed labels and ordered product children."""

    def __init__(self, start, end, rows, chunks, low, high, out):
        require(pins(start) & pins(end) <= rows)
        self.distance = sum((start[i] != end[i] for i in start))
        require(0 <= low <= high <= self.distance)
        self.bounds = (high, self.distance - low)
        self.donor = labels(start, {j: q for j, (_, q, _) in enumerate(chunks)})
        w = out.setdefault("proof", Budget())
        self.order, self.rep = interval_order(start, rows, chunks, w)
        self.dirs = [Direction(start, end, rows, chunks, i, out.setdefault(t, Budget()))
                     for i, t in enumerate(("left", "right"))]
        self.forward, self.reverse = self.dirs
        require(self.forward.signs == self.reverse.signs and self.forward.on == self.reverse.on)
        self.circuits = tuple((z.circuit for z in self.dirs))
        c, d = self.circuits
        require(c.root.proof == d.root.proof and c.live == d.live)
        for p in c.live:
            w.charge("align", 1)
            require(structure(c, p) == structure(d, p))
        totals = [(sum(z.counts.values()), sum(n for j, n in z.counts.items() if j <= limit))
                  for z, limit in zip(self.dirs, self.bounds)]
        self.n = out["volume"] = intersection(*totals)

    def accept(self, active, w):
        changes = set(active) ^ self.donor
        signs = {s if j in changes else -s for j, s in self.forward.signs.items()}
        require(self.forward._expand(signs) == changes)
        c = self.circuits[0]
        yes = {0}
        for p in c.live:
            w.charge("accept", 1)
            op, x, y = structure(c, p)
            if op == "add":
                require(x not in yes or y not in yes)
                accepted = x in yes or y in yes
            else:
                accepted = x in yes and y in (signs if op == "lit" else yes)
            if accepted:
                yes.add(p)
        require(c.root.proof in yes)
        return yes

    def walk(self, rank, out, active=None):
        """Visit a derivation, multiplying pending siblings and charging chosen shifts."""
        inverse = active is not None
        if not inverse and (type(rank) != int or not 0 <= rank < self.n):
            raise ValueError("rank")
        w = out.setdefault("walk", Budget())
        yes = self.accept(active, w) if inverse else None
        ws = [out.setdefault(t, Budget()) for t in ("forward", "reverse")]
        paid = [0, 0]

        def extend(i, e, suffix):
            """Convolve one right sibling with all outer pending factors."""
            shift, y = suffix
            x = self.circuits[i].values[e.gate]
            if x == [1] or y == [1]:
                return (shift + e.shift, y if x == [1] else x)
            b = ws[i]
            b.charge("live", 1)
            b.charge("pairs", len(x) * len(y))
            b.charge("coefficients", len(x) + len(y) - 1, 2000000)
            row = [0] * (len(x) + len(y) - 1)
            for j, a in enumerate(x):
                if a:
                    for k, n in enumerate(y):
                        row[j + k] += a * n
            require(max(row).bit_length() <= 8192)
            return (shift + e.shift, row)

        def sub(i, e, suffix):
            """Count the proposed block by one directional distance bound."""
            shift, y = suffix
            x = self.circuits[i].values[e.gate]
            b = ws[i]
            b.charge("coefficients", 1 + len(y), 2000000)
            b.charge("slice", len(x) + len(y))
            prefix = list(accumulate(y, initial=0))
            limit = self.bounds[i] - paid[i] - e.shift - shift
            passing = sum(n * prefix[min(len(y), max(0, limit-j+1))]
                          for j, n in enumerate(x))
            return sum(x) * prefix[-1], passing

        skipped = 0
        remaining = self.n
        stack = [(tuple((c.root for c in self.circuits)), ((0, [1]), (0, [1])))]
        signs = set()
        while stack:
            w.charge("select", 1)
            edges, tail = stack.pop()
            p = edges[0].proof
            if not p:
                for i in range(2):
                    paid[i] += edges[i].shift
                continue
            a, b = ([], [])
            for i, c in enumerate(self.circuits):
                op, x, y, base = c.proofs[p]
                a.append(x)
                b.append(y)
                # Incoming shifts can include forced costs outside this proof.
                paid[i] += edges[i].shift - base
            if op == "mul":
                # Popping the right sibling restores its outer suffix.
                stack.append((b, tail))
                stack.append((a, [extend(i, b[i], tail[i]) for i in range(2)]))
            elif op == "lit":
                require(b[0] not in signs and -b[0] not in signs)
                signs.add(b[0])
                stack.append((a, tail))
            else:
                left = intersection(*(sub(i, a[i], tail[i]) for i in range(2)))
                require(0 <= left <= remaining)
                choose = a[0].proof in yes if inverse else rank - skipped < left
                if choose:
                    remaining = left
                else:
                    remaining -= left
                    skipped += left
                stack.append((a if choose else b, tail))
        require(remaining == 1 and (inverse or rank == skipped))
        changes = self.forward._expand(signs)
        result = self.donor ^ changes
        if inverse:
            require(set(active) == result)
        for i, z in enumerate(self.dirs):
            require(z.address(changes, w)[0] == paid[i] <= self.bounds[i])
        out.update(rank=skipped, active=sorted(result), lo=paid[0], hi=self.distance - paid[1])
        return result


def select_derivation(start, end, rows, chunks, low, high, rank, out):
    """Select a visible output, verify its inverse rank and construct a physical lift."""
    out["rank_order"] = "derivation-v1"
    index = SuffixIndex(start, end, rows, chunks, low, high, out)
    if not index.n:
        return None
    if rank is None:
        rank = index.n//2
    active = index.walk(rank, out)
    inverse = out["inverse"] = {}
    index.walk(None, inverse, active)
    require(inverse["rank"] == rank)
    return realize(start, end, rows, chunks, low, high, index.order, index.rep,
                   active, out["lo"], out["hi"], out)

"""Exact navigation of screened byte maps for any nonnegative donor weight."""

import argparse
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
import json
from struct import iter_unpack, pack

from affine_sweep import bits, sweep
from attached_inverse import invert, lift, observe, satisfies
from attached_ordinal import fingerprint
from attached_rules import TRUE
from migration_check import require
from order_blocks import Work
from preference_cores import conflict, simplify_units, soft
from screened_median import Problem
from source_ordinal import digest


PROBLEM = "7186d68a3909f1c3764a791d6aae0a62e7d7cb845e61557577592c0809e55654"
EXPECTED = {
    "old": "6f281c600fcb63bc73886c89b4ea8f29b8e70b3ad7a091e0e00ac06f7fc86efd",
    "new": "e14a038cf4713949e5f3f4c2535d933c9edc85ddb53894723e4907565d4eb811",
}


def encode(masks):
    """Walk backwards from the donor. Mark the last flip per transition."""
    require(masks and masks[-1] == 0)
    data = bytearray()
    for i in range(len(masks)-1, 0, -1):
        change = masks[i] ^ masks[i-1]
        require(0 < change < 1 << 32768)
        for j in bits(change):
            last = j == change.bit_length()-1
            data.extend(pack(">H", j | (0x8000 if last else 0)))
    return bytes(data)


def decode(data, cost, base, votes):
    """Recover intercepts, slopes, masks and rational breakpoints from flips."""
    require(len(data) % 2 == 0 and len(data) <= 2 * len(cost) * 4095)
    a, b, z = base, 0, 0
    reverse = []
    previous = -1
    for word, in iter_unpack(">H", data):
        j = word & 0x7fff
        require(previous < j < len(cost))
        if previous < 0:
            old_a, old_b, old_z = a, b, z
        da, db = cost[j]
        sign = -1 if z >> j & 1 else 1
        a += sign * da
        b += sign * db
        z ^= 1 << j
        previous = j
        if word & 0x8000:
            require(b > old_b and a < old_a and len(reverse) < 4095)
            t = Fraction(old_a-a, votes*(b-old_b))
            require(not reverse or t < reverse[-1][0])
            reverse.append((t, old_a, old_b, old_z))
            previous = -1
    require(previous < 0)
    return [(Fraction(0), a, b, z)] + reverse[::-1]


def quick(T, E, idx, units, w):
    """Test a deletion by propagating only newly affected clauses."""
    todo = []
    fixed = set()

    def inspect(c):
        w.charge('shrink', len(c))
        if not fixed.isdisjoint(c):
            return True
        left = 0
        for i in c:
            if -i not in fixed:
                if left:
                    return True
                left = i
        if not left:
            return False
        todo.append(left)
        return True

    pending = defaultdict(list)
    todo.append(TRUE)
    todo.extend(units)
    for j in E:
        for c in T[j]:
            if len(c) == 1:
                todo.append(c[0])
            else:
                for i in c:
                    pending[-i].append(c)
    for i in todo:
        if i in fixed:
            continue
        if -i in fixed:
            return True
        fixed.add(i)
        for c in idx.get(i, ()):
            if not inspect(c):
                return True
        for c in pending.get(i, ()):
            if not inspect(c):
                return True
    return False


def validate(C, F, target, z, w, idx, units):
    """Return a model or a rechecked explanation for the forbidden pattern."""
    T = [soft(r, g, target[j] ^ bool(z >> j & 1)) for j, (_, _, r, g, b, v) in enumerate(F)]
    E = conflict(C, T, range(len(T)), w)
    if E is not None:
        require(E)
        for j in sorted(E):
            if j not in E:
                continue
            if quick(T, E - {j}, idx, units, w):
                E = E - {j}
        require(simplify_units(C + [c for j in sorted(E) for c in T[j]], w) is None)
        return E
    fixed, R = simplify_units(C + [c for t in T for c in t], w)
    x = {abs(i): i > 0 for i in fixed}
    if R:
        raise OverflowError('residual')
    return x


def labels(chunks, x):
    model = x | {TRUE: True}
    return [all(model[abs(i)] == (i > 0) for i in (r, g)) for _, _, r, g, _, _ in chunks]


class Response:
    """Compile one donor curve or recover its verified lines from a flip stream."""

    def __init__(self, problem, side, data=None):
        require(problem.mapping == PROBLEM and side in EXPECTED)
        self.problem = problem
        self.side = side
        a = problem.a
        state = problem.old if side == "old" else problem.new
        w = Work()
        image = observe(a.atlas.paths, state, w)
        donor, _ = invert(a.atlas, image, a.source, a.rules, a.archive, w)
        for i, args in a.gates.items():
            donor[i] = satisfies(args, donor)
        require(all(satisfies(c, donor) for c in problem.clauses))
        self.target = labels(problem.chunks, donor)
        self.idx = defaultdict(list)
        self.units = []
        for c in problem.clauses:
            if len(c) == 1:
                self.units.append(c[0])
            else:
                for i in c:
                    self.idx[-i].append(c)

        n = a.total
        cost = []
        base = 0
        for (*_, b, v), present in zip(problem.chunks, self.target, strict=True):
            support = v if present else n-v
            base += b * (n-support)
            cost.append((b * (2*support-n), b))
        self.work = Work()
        if data is None:
            curve, _ = sweep(cost, lambda z: self.model(z, self.work), self.work)
            require(all(m == 0 for _, _, _, _, m in curve))
            data = encode([z for _, _, _, z, _ in curve])
            lines = decode(data, cost, base, n)
            require(lines == [(t/n, u+base, b, z) for t, u, b, z, _ in curve])
        else:
            lines = decode(data, cost, base, n)
        self.mapping = digest([[str(t), u, b, z] for t, u, b, z in lines])
        require(self.mapping == EXPECTED[side])
        self.data = data
        self.lines = lines
        self.starts = [t for t, *_ in lines]
        self.reversals = [k for k in range(1, len(lines)) if lines[k][3] & ~lines[k-1][3]]

    def model(self, z, work):
        p = self.problem
        x = validate(p.clauses, p.chunks, self.target, z, work, self.idx, self.units)
        if isinstance(x, dict):
            require(x.keys() == p.a.source | p.a.gates.keys())
            require(all(satisfies(c, x) for c in p.clauses))
            actual = labels(p.chunks, x)
            require(z == sum(1 << j for j, h in enumerate(actual) if h != self.target[j]))
        return x

    def locate(self, weight):
        """At a crossing choose the right-hand winner, also optimal at equality."""
        require(type(weight) in (int, Fraction) and weight >= 0)
        return bisect_right(self.starts, weight) - 1

    def select(self, weight):
        a = self.problem.a
        k = self.locate(weight)
        _, loss, distance, z = self.lines[k]
        x = self.model(z, Work())
        require(isinstance(x, dict))
        actual = labels(self.problem.chunks, x)
        score = delta = 0
        for j, (*_, b, v) in enumerate(self.problem.chunks):
            score += b * (a.total-v if actual[j] else v)
            delta += b * (actual[j] != self.target[j])
        require((score, delta) == (loss, distance))
        full = lift(a.atlas, {i: x[i] for i in a.source}, a.archive)
        return observe(a.atlas.paths, a.atlas.materialize(full), Work()), full


def inspect(problem, side, weight):
    response = Response(problem, side)
    replay = Response(problem, side, response.data)
    require(replay.lines == response.lines)
    for i, t in enumerate(response.starts):
        require(replay.locate(t) == i)
        if i:
            require(replay.locate((response.starts[i-1]+t)/2) == i-1)
    k = response.locate(weight)
    files, model = replay.select(weight)
    rank = problem.a.rank(files)
    require(problem.a.select(rank) == (files, model))
    t, loss, distance, _ = response.lines[k]
    n = len(response.lines)
    return dict(side=side, mapping=response.mapping, intervals=n, reversals=response.reversals,
                work=response.work, flip_bytes=len(response.data),
                dense_bytes=n*((len(response.target)+7)//8), first=str(response.starts[1]),
                last=str(response.starts[-1]), selected=k, start=str(t), weight=str(weight),
                loss=loss, distance=distance, image=fingerprint(files), attached_ordinal=rank)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=["old", "new", "both"], default="both")
    parser.add_argument("--weight", type=Fraction, default=Fraction(1, 10))
    args = parser.parse_args()
    problem = Problem()
    for side in EXPECTED if args.side == "both" else [args.side]:
        print(json.dumps(inspect(problem, side, args.weight), sort_keys=True))


if __name__ == "__main__":
    main()

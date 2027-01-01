"""Compile and check a two-team handoff. Only standard library plus sibling modules."""
import argparse
import json
from pathlib import Path
from typing import NamedTuple

from consider import generators, insert
from flexible import layers
from inevitable import find, verify
from maxport import decide
from rectangle import one
from triangular import price


def edges(items, n):
    if not isinstance(items, (list, tuple)) or any(
            not isinstance(e, (list, tuple)) or len(e) != 2 or e[0] == e[1]
            or any(type(i) is not int or not 0 <= i < n for i in e) for e in items):
        raise ValueError("invalid edge list")
    return tuple(map(tuple, items))


def complete(order, group):
    return all(order[j] >> i & 1 for i, _ in group for _, j in group)


def partition(order, cross, limit, work):
    """Partition original covers into at most limit complete rectangles."""
    buckets = []
    if len(cross) > 500:
        return None

    def visit(h):
        work["color"] += 1
        if work["color"] > 10000:
            raise OverflowError("grouping")
        if h == len(cross):
            return tuple(tuple(group) for group in buckets)
        edge = cross[h]
        for group in buckets:
            if complete(order, group+[edge]):
                group.append(edge)
                result = visit(h+1)
                group.pop()
                if result is not None:
                    return result
        if len(buckets) < limit:
            buckets.append([edge])
            result = visit(h+1)
            buckets.pop()
            return result
        return None

    try:
        return visit(0)
    except OverflowError:
        return None


class Program(NamedTuple):
    order: tuple
    local: tuple
    signals: tuple
    tests: tuple
    lower: int
    upper: int

    def label(self, produced):
        return sum(1 << h for h, need in enumerate(self.signals) if not need & ~produced)

    def ready(self, j, own, received):
        return (not own >> j & 1 and not self.local[j] & ~own
                and not self.tests[j] & ~received)


class Problem:
    def __init__(self, jobs, producers, precedence, height=None):
        if type(jobs) is not int or jobs < 0:
            raise ValueError("invalid job count")
        if not isinstance(producers, (list, tuple)) or any(
                type(i) is not int or not 0 <= i < jobs for i in producers):
            raise ValueError("invalid producers")
        self.first = sum(1 << i for i in set(producers))
        self.teams = tuple(1-(self.first >> i & 1) for i in range(jobs))
        self.base = insert(tuple(1 << i for i in range(jobs)), edges(precedence, jobs))
        if self.base is None or any(self.teams[i] > self.teams[j] for i, j in precedence):
            raise ValueError("cyclic or reverse dependency")
        self.cross = tuple((i, j) for i, j in generators(self.base)
                           if self.teams[i] != self.teams[j])
        h = len(layers(self.base, ()))
        self.height = h if height is None else height
        if type(self.height) is not int or self.height < h:
            raise ValueError("infeasible height")

    def compile(self):
        self.work = dict(color=0, states=0, fixes=0)
        p = self.base
        lower = find(p, self.first, self.height).pairs
        z = one(p, self.teams)
        if z is not None and z.height <= self.height:
            extra = z.edges
        else:
            extra = ()
            initial = price(p, self.first).worst
            for k in range(max(len(lower), 2), initial):
                ans = decide(p, self.first, self.height, k)
                self.work["states"] += ans.states
                self.work["fixes"] += ans.checks
                if ans.jumps is not None:
                    extra = ans.jumps
                    break
                if not ans.exact:
                    break
        q = insert(p, extra)
        bound = price(q, self.first).worst
        groups = partition(q, self.cross, bound, self.work)
        return dict(extra=extra, groups=groups, lower=lower, upper=bound)

    def check(self, bundle):
        if not isinstance(bundle, dict) or set(bundle) != {"extra", "groups", "lower", "upper"}:
            raise ValueError("invalid bundle")
        n = len(self.base)
        extra = edges(bundle["extra"], n)
        if any(self.teams[i] != self.teams[j] for i, j in extra):
            raise ValueError("nonlocal change")
        q = insert(self.base, extra)
        if q is None or len(layers(q, ())) > self.height:
            raise ValueError("cycle or excessive height")
        lower = edges(bundle["lower"], n)
        if lower and not verify(self.base, self.first, self.height, lower):
            raise ValueError("invalid lower proof")
        upper = bundle["upper"]
        if type(upper) is not int or upper < len(lower):
            raise ValueError("invalid upper bound")
        groups = bundle["groups"]
        local = [0]*n
        tests = [0]*n
        for i, j in tuple(generators(self.base))+extra:
            if self.teams[i] == self.teams[j]:
                local[j] |= 1 << i
        signals = []
        if groups is None:
            if price(q, self.first).worst != upper:
                raise ValueError("wrong signature price")
            lookup = {}
            for j, mask in enumerate(q):
                need = mask & self.first
                if self.teams[j] and need:
                    if need not in lookup:
                        lookup[need] = len(signals)
                        signals.append(need)
                    tests[j] = 1 << lookup[need]
        else:
            if not isinstance(groups, (list, tuple)) or len(groups) != upper:
                raise ValueError("wrong number of groups")
            retained = []
            for h, raw in enumerate(groups):
                group = edges(raw, n)
                if not group or not complete(q, group):
                    raise ValueError("group lacks a required dependency")
                retained.extend(group)
                signals.append(sum(1 << i for i in {i for i, j in group}))
                for i, j in group:
                    tests[j] |= 1 << h
            if sorted(retained) != sorted(self.cross):
                raise ValueError("foreign cover partition mismatch")
        return Program(q, tuple(local), tuple(signals), tuple(tests), len(lower), upper)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", type=Path)
    parser.add_argument("--check", type=Path, metavar="BUNDLE")
    args = parser.parse_args()
    problem = Problem(**json.loads(args.problem.read_text()))
    data = json.loads(args.check.read_text()) if args.check else problem.compile()
    program = problem.check(data)
    if args.check:
        print(json.dumps(program._asdict()))
    else:
        print(json.dumps(data))

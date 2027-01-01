"""Synthesize the smallest common first batch for two proposed query schedules."""

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from acquisition import Catalog, Plan, Planner, _digest, _key
from line_edits import read_snapshot
from products import _volume, bits, inclusion


def _separate(common, left, right, work):
    """Hit every opposite losing pair's difference on common probes."""
    if len(left) * len(right) > 5_000_000:
        raise OverflowError("too many conflicts")
    edges = set()
    for a in left:
        for b in right:
            work["pairs"] += 1
            edge = (a ^ b) & common
            if not edge:
                return None
            edges.add(edge)
            if len(edges) > 100_000:
                raise OverflowError("too many different conflicts")
    work["edges"] = len(edges)
    order = sorted(edges, key=lambda e: (e.bit_count(), e))
    best = common
    visited = set()

    def search(chosen):
        nonlocal best
        if chosen.bit_count() >= best.bit_count() or chosen in visited:
            return
        visited.add(chosen)
        if len(visited) > 100_000:
            raise OverflowError("separator search limit")
        for edge in order:
            work["scans"] += 1
            if work["scans"] > 5_000_000:
                raise OverflowError("separator scan limit")
            if not edge & chosen:
                for b in bits(edge):
                    search(chosen | b)
                return
        best = chosen

    search(0)
    work["states"] = len(visited)
    return best


def _confirmed(keys, answers):
    available = set(keys)
    for entry in answers:
        key = _key(entry)
        if key not in available:
            raise ValueError("duplicate or unexpected confirmation")
        available.remove(key)
    return available


@dataclass(frozen=True)
class Dispatch:
    identity: str
    first: tuple
    switch: frozenset
    plans: tuple

    def _route(self, identity, passes):
        if identity != self.identity:
            raise ValueError("dispatch fingerprint mismatch")
        lost = _confirmed(self.first, passes)
        if len(lost) > self.plans[0].failures:
            raise ValueError("first batch exceeds failure allowance")
        plan = self.plans[int(frozenset(lost) in self.switch)]
        remaining = tuple(k for k in plan.keys if k not in self.first)
        return plan, remaining, lost

    def next_batch(self, identity, first_passes):
        return self._route(identity, first_passes)[1]

    def recover(self, identity, first_passes, second_passes):
        plan, remaining, lost = self._route(identity, first_passes)
        lost |= _confirmed(remaining, second_passes)
        if len(lost) > plan.failures:
            raise ValueError("answers exceed failure allowance")
        return plan.recover(plan.identity, [k for k in plan.keys if k not in lost])


def dispatch(planner, schedules, target, ceiling, *, failures=2, work=None):
    """Minimize first-round observations for two fixed lists, or return None."""
    if type(target) is not int or target < 1 or type(ceiling) is not int or ceiling < 0:
        raise ValueError("invalid target or ceiling")
    if type(failures) is not int or not 0 <= failures <= 2:
        raise ValueError("expected 0..2 failures")
    lists = tuple(tuple(sorted(map(_key, row))) for row in schedules)
    if len(lists) != 2 or any(len(set(row)) != len(row) for row in lists):
        raise ValueError("expected two duplicate-free schedules")
    if set().union(*lists) != planner.optional:
        raise ValueError("schedules must cover exactly the optional keys")
    if max(map(len, lists)) > 98:
        raise OverflowError("schedule limit")
    work = work if work is not None else {}
    stats = Counter()
    work["verification"] = stats
    cat = planner.catalog
    domains = tuple((1 << len(row)) - 1 for row in cat.variants)
    base = cat.solve().best()
    if base is None or ceiling < base.worst:
        return None
    extra = ceiling - base.worst
    if extra > 32:
        raise ValueError("ceiling exceeds minimum plus 32")
    minimum, scores = inclusion(domains, cat.boxes, cat.costs, extra, Counter())
    if minimum + cat.constant != base.worst:
        raise ArithmeticError("inconsistent minimum")
    # A key excluded even with every option available cannot help any outcome.
    keep = tuple(sum(1 << j for j, v in enumerate(row) if v >= target) for row in scores)
    if not all(keep):
        return None
    boxes = tuple(box for box in cat.boxes if all(keep[p] & s for p, s in box))
    positions = {k: pos for pos, k in planner.labels.items()}
    free = list(keep)
    classes = {}
    ids = {}
    for i, k in enumerate(sorted(planner.optional)):
        p, b = positions[k]
        ids[k] = 1 << i
        free[p] &= ~b
        if keep[p] & b:
            pattern = tuple(j for j, box in enumerate(boxes)
                            if any(i == p and s & b for i, s in box))
            classes[k] = (p, cat.costs[p][b.bit_length() - 1], pattern)

    identity = _digest(["dispatch-v1", planner.identity, lists, target, ceiling, failures])
    plans, losses = [], []
    for keys in lists:
        full = list(free)
        for k in keys:
            p, b = positions[k]
            full[p] |= keep[p] & b
        cache = {}
        failed = []
        for n in range(failures + 1):
            for missing in combinations(keys, n):
                stats["outcomes"] += 1
                sig = tuple(sorted(classes[k] for k in missing if k in classes))
                if sig not in cache:
                    stats["solves"] += 1
                    if stats["solves"] > 500:
                        raise OverflowError("signature limit")
                    available = full.copy()
                    for k in missing:
                        p, b = positions[k]
                        available[p] &= ~b
                    front = _volume(tuple(available), boxes, cat.costs, Counter())
                    cache[sig] = any(c + cat.constant <= ceiling and v >= target
                                     for c, v, _ in front)
                if not cache[sig]:
                    failed.append(sum(ids[k] for k in missing))
        losses.append(failed)
        plans.append(Plan(identity, keys, 1, failures, ceiling, target, cat, tuple(free),
                          tuple((p, b & keep[p]) for p, b in map(positions.get, keys))))
    work["losses"] = list(map(len, losses))
    work["separator"] = Counter()
    common = sum(ids[k] for k in set(lists[0]) & set(lists[1]))
    first = _separate(common, *losses, work["separator"])
    if first is None:
        return None
    probes = tuple(k for k, b in ids.items() if b & first)
    switch = frozenset(frozenset(k for k in probes if ids[k] & m) for m in losses[0])
    return Dispatch(identity, probes, switch, tuple(plans))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--answers", type=Path)
    parser.add_argument("--address", type=int, default=0)
    args = parser.parse_args()
    spec = json.loads(args.manifest.read_bytes())
    cat = Catalog(*(read_snapshot(spec[k]) for k in ("old", "new", "target")), spec["offers"])
    schedules = spec["schedules"]
    optional = sorted({_key(k) for row in schedules for k in row})
    planner = Planner(cat, optional, expected=spec["identity"])
    work = {}
    policy = dispatch(planner, schedules, spec["volume"], spec["ceiling"], work=work)
    out = dict(feasible=policy is not None, work=work)
    if policy:
        out.update(dispatch=policy.identity, first=policy.first)
        if args.answers:
            ans = json.loads(args.answers.read_bytes())
            out["second"] = policy.next_batch(ans["dispatch"], ans["first"])
            if "second" in ans:
                product = policy.recover(ans["dispatch"], ans["first"], ans["second"])
                out.update(product=product.identity, worst=product.worst,
                           volume=str(product.volume), mask=hex(product.decode(args.address)))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

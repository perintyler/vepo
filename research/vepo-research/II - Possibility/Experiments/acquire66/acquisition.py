"""Plan a fixed batch of projection checks, then select a product from confirmations."""

import argparse
import hashlib
import json
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from batches import batches
from catalog import Catalog, Product
from line_edits import read_snapshot
from products import _volume, bits, inclusion


def _digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def _key(value):
    if (not isinstance(value, (list, tuple)) or len(value) != 2
            or not isinstance(value[0], str) or type(value[1]) is not int or value[1] < 0):
        raise ValueError("expected [path, nonnegative local mask]")
    return tuple(value)


@dataclass(frozen=True)
class Plan:
    identity: str
    keys: tuple
    count: int
    failures: int
    ceiling: int
    target: int
    catalog: Catalog
    free: tuple
    positions: tuple

    def recover(self, identity, positives):
        """Treat every unconfirmed batch key as unavailable. Never infer a pass."""
        if identity != self.identity:
            raise ValueError("plan fingerprint mismatch")
        locations = dict(zip(self.keys, self.positions, strict=True))
        domains = list(self.free)
        for answer in positives:
            key = _key(answer)
            if key not in locations:
                raise ValueError("unexpected or duplicate confirmation")
            p, b = locations.pop(key)
            domains[p] |= b
        cat = self.catalog
        front = _volume(tuple(domains), cat.boxes, cat.costs, Counter())
        for cost, size, selected in reversed(front):
            if cost + cat.constant > self.ceiling or size < self.target:
                continue
            choices = tuple(tuple(row[b.bit_length() - 1] for b in bits(m))
                            for row, m in zip(cat.variants, selected))
            if (math.prod(map(len, choices)) != size
                    or any(m & ~d for m, d in zip(selected, domains))
                    or any(all(selected[p] & s for p, s in box) for box in cat.boxes)):
                raise ArithmeticError("invalid recovered choices")
            actual = sum(max(row[b.bit_length() - 1] for b in bits(m))
                         for row, m in zip(cat.costs, selected))
            if actual != cost:
                raise ArithmeticError("incorrect cost")
            key = hashlib.sha256(bytes.fromhex(cat.identity) + json.dumps(selected).encode())
            return Product(cost + cat.constant, size, key.hexdigest(), cat.groups, choices)
        if len(locations) <= self.failures:
            raise ArithmeticError("guaranteed product missing")
        return None


class Planner:
    """Partition a trusted Catalog into free choices and optional per-file checks."""

    def __init__(self, catalog, optional, *, expected=None):
        self.catalog = catalog
        self.labels = {}
        for i, (path, group, row) in enumerate(zip(catalog.paths, catalog.groups,
                                                  catalog.variants, strict=True)):
            group_bits = tuple(bits(group))
            for j, mask in enumerate(row):
                local = sum(1 << k for k, b in enumerate(group_bits) if b & mask)
                self.labels[i, 1 << j] = (path, local)
        self.optional = frozenset(_key(key) for key in optional)
        if len(self.optional) != len(optional) or not self.optional <= set(self.labels.values()):
            raise ValueError("unexpected or duplicate optional key")
        self.identity = _digest([catalog.identity, sorted(self.optional)])
        if expected is not None and self.identity != expected:
            raise ValueError("planner fingerprint mismatch")

    def plan(self, target, *, extra=0, failures=0, work=None):
        """Minimize check count. None means infeasible. Refuse coupled projections."""
        if type(target) is not int or target < 1:
            raise ValueError("positive target required")
        if type(failures) is not int or not 0 <= failures <= 2:
            raise ValueError("expected 0..2 failures")
        cat = self.catalog
        domains = tuple((1 << len(row)) - 1 for row in cat.variants)
        projection = Counter()
        diagram = Counter()
        if work is not None:
            work.update(projection=projection, diagram=diagram)
        minimum, scores = inclusion(domains, cat.boxes, cat.costs, extra, projection)
        if minimum is None:
            return None
        keep = tuple(sum(1 << i for i, v in enumerate(row) if v >= target) for row in scores)
        if not all(keep):
            return None
        if any(all(keep[p] & s for p, s in box) for box in cat.boxes):
            raise ValueError("retained menus still interact")
        constant = 1
        budget = minimum + extra
        free = []
        rows = []
        for p, m in enumerate(keep):
            fixed, paid = [], []
            mask = 0
            low = min(cat.costs[p][b.bit_length() - 1] for b in bits(m))
            budget -= low
            for b in bits(m):
                price = cat.costs[p][b.bit_length() - 1] - low
                if self.labels[p, b] in self.optional:
                    paid.append((price, b))
                else:
                    fixed.append(price)
                    mask |= b
            free.append(mask)
            if not paid and max(fixed) == 0:
                constant *= len(fixed)
            else:
                rows.append((p, sorted(fixed), sorted(paid)))
        if budget < 0:
            return None
        if len(rows) > 32:
            raise OverflowError("too many nonconstant paths")
        rows.sort(key=lambda row: (len(row[2]), row[0]))
        prices = [(fixed, [c for c, b in paid]) for p, fixed, paid in rows]
        request = (target + constant - 1) // constant
        selected, count = batches(prices, budget, request, failures, diagram)
        if selected is None:
            return None
        positions = tuple((p, b) for (p, fixed, paid), k in zip(rows, selected, strict=True)
                          for c, b in paid[:k])
        keys = tuple(self.labels[pos] for pos in positions)
        ceiling = minimum + extra + cat.constant
        identity = _digest([self.identity, ceiling, target, failures, keys])
        return Plan(identity, keys, count, failures, ceiling, target, cat,
                    tuple(free), positions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--target", type=int, required=True, help="minimum independent volume")
    parser.add_argument("--extra", type=int, default=0)
    parser.add_argument("--failures", type=int, default=0)
    parser.add_argument("--answers", type=Path)
    parser.add_argument("--address", type=int, default=0)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_bytes())
    cat = Catalog(*(read_snapshot(data[k]) for k in ("old", "new", "target")), data["offers"])
    planner = Planner(cat, data["optional"], expected=data["identity"])
    work = {}
    plan = planner.plan(args.target, extra=args.extra, failures=args.failures, work=work)
    out = dict(work=work, feasible=bool(plan))
    if plan:
        out.update(plan=plan.identity, checks=plan.keys, prefix_vectors=str(plan.count),
                   ceiling=plan.ceiling)
        if args.answers:
            answers = json.loads(args.answers.read_bytes())
            product = plan.recover(answers["plan"], answers["positives"])
            out["recovered"] = bool(product)
            if product:
                out.update(product=product.identity, worst=product.worst, volume=str(product.volume),
                           mask=hex(product.decode(args.address)))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

"""Optimize and address independent file choices from a finite source catalog."""

import argparse
import hashlib
import json
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from alignment import Budget, distance
from line_edits import _lines, compile_family, read_snapshot
from products import _volume, bits
from synthesis import _group


def _put(digest, value):
    digest.update(len(value).to_bytes(8, "big"))
    digest.update(value)


def _rectangles(clauses, owners, variants):
    boxes = set()
    for clause in clauses:
        bad = {}
        for literal in clause:
            bit = 1 << (abs(literal) - 1)
            p = owners[bit]
            # On one path, all literals must be false in the same variant.
            fails = sum(1 << i for i, mask in enumerate(variants[p])
                        if bool(mask & bit) == (literal < 0))
            bad[p] = bad.get(p, fails) & fails
        if all(bad.values()):
            boxes.add(tuple(sorted(bad.items())))
    return tuple(sorted(boxes))


@dataclass(frozen=True)
class Product:
    """One guaranteed Cartesian product. Addresses use the first path fastest."""
    worst: int
    volume: int
    identity: str
    groups: tuple
    choices: tuple

    def decode(self, address):
        if type(address) is not int or not 0 <= address < self.volume:
            raise IndexError("address outside product")
        mask = 0
        for row in self.choices:
            address, index = divmod(address, len(row))
            mask |= row[index]
        return mask

    def encode(self, mask):
        if type(mask) is not int or mask < 0:
            raise ValueError("invalid mask")
        rank = 0
        for group, row in zip(reversed(self.groups), reversed(self.choices)):
            value = mask & group
            try:
                index = row.index(value)
            except ValueError:
                raise ValueError("mask outside product") from None
            rank = rank * len(row) + index
            mask ^= value
        if mask:
            raise ValueError("unknown bits")
        return rank


@dataclass(frozen=True)
class Frontier:
    products: tuple
    work: dict

    def best(self, extra=0):
        """Use None for the unrestricted maximum. Empty means infeasible."""
        if extra is not None and (type(extra) is not int or not 0 <= extra <= 32):
            raise ValueError("expected 0..32 extra edits or None")
        if not self.products:
            return None
        if extra is None:
            return self.products[-1]
        limit = self.products[0].worst + extra
        return next(p for p in reversed(self.products) if p.worst <= limit)


class Catalog:
    """Compile a bounded explicit list of choices at each changed path.

    offers[path] contains local integers with bit zero the first hunk in
    this file. Public pin masks and Product masks use global family bits.
    Input maps are trusted bounded snapshots. No native label is inferred.
    """

    def __init__(self, old, new, target, offers, *, expected=None):
        digest = hashlib.sha256(b"source-catalog-v1")
        for snapshot in (old, new, target):
            if len(snapshot) > 10_000 or sum(map(len, snapshot.values())) > 16 * 1024**2:
                raise OverflowError("snapshot limit")
            _put(digest, str(len(snapshot)).encode())
            for path, buf in sorted(snapshot.items()):
                if buf.count(b"\n") + int(bool(buf) and not buf.endswith(b"\n")) > 15000:
                    raise OverflowError("record limit")
                _put(digest, path.encode())
                _put(digest, buf)
        family = compile_family(old, new)
        self.family = family
        self.budget = Budget()
        self.constant = 0
        paths = _group(family, target)
        names, groups, variants, costs = [], [], [], []
        owners = {}
        total = 0
        for path, sites in sorted(paths.items()):
            group = sum(bit for bit, _ in sites)
            goal = _lines(target.get(path, b""))
            if not group:
                self.constant += distance(_lines(old.get(path, b"")), goal, self.budget)
                continue
            if path not in offers:
                raise ValueError("missing file menu")
            if len(names) >= 256 or len(offers[path]) > 16:
                raise OverflowError("menu limit")
            ids = list(bits(group))
            for bit in ids:
                owners[bit] = len(names)
            if any(type(x) is not int or x < 0 or x >> len(ids) for x in offers[path]):
                raise ValueError("invalid local mask")
            local = sorted(set(offers[path]))
            if not local:
                raise ValueError("empty file menu")
            total += len(local)
            if total > 600:
                raise OverflowError("variant limit")
            names.append(path)
            groups.append(group)
            row, scores = [], []
            _put(digest, path.encode())
            _put(digest, hex(group).encode())
            _put(digest, str(len(local)).encode())
            for value in local:
                mask = sum(b for i, b in enumerate(ids) if value >> i & 1)
                records = [r for bit, words in sites for r in words[bool(bit & mask)]]
                _put(digest, hex(mask).encode())
                _put(digest, b"".join(records))
                row.append(mask)
                scores.append(distance(records, goal, self.budget))
            variants.append(tuple(row))
            costs.append(tuple(scores))
        if set(names) != set(offers):
            raise ValueError("unexpected file menu")
        _put(digest, json.dumps(family.clauses).encode())
        self.identity = digest.hexdigest()
        if expected is not None and expected != self.identity:
            raise ValueError("catalog fingerprint mismatch")
        self.paths = tuple(names)
        self.groups = tuple(groups)
        self.variants = tuple(variants)
        self.costs = tuple(costs)
        self.boxes = _rectangles(family.clauses, owners, variants)

    def solve(self, *, on=0, off=0):
        if any(type(x) is not int or x < 0 or x >> len(self.family.gains)
               for x in (on, off)) or on & off:
            raise ValueError("invalid pins")
        domains = tuple(sum(1 << i for i, x in enumerate(row)
                            if not (x & off or group & on & ~x))
                        for group, row in zip(self.groups, self.variants))
        work = Counter()
        products = []
        for cost, size, selected in _volume(domains, self.boxes, self.costs, work):
            if (math.prod(m.bit_count() for m in selected) != size
                    or any(m & ~d for m, d in zip(selected, domains))
                    or any(all(selected[p] & s for p, s in box) for box in self.boxes)):
                raise ArithmeticError("invalid Cartesian product")
            check = sum(max(row[b.bit_length() - 1] for b in bits(m))
                        for row, m in zip(self.costs, selected))
            if check != cost:
                raise ArithmeticError("invalid worst-case cost")
            choices = tuple(tuple(row[b.bit_length() - 1] for b in bits(m))
                            for row, m in zip(self.variants, selected))
            identity = hashlib.sha256(bytes.fromhex(self.identity)
                                      + json.dumps(selected).encode()).hexdigest()
            products.append(Product(self.constant + cost, size, identity, self.groups, choices))
        return Frontier(tuple(products), dict(work))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--extra", type=int, default=0)
    parser.add_argument("--address", type=int, default=0)
    for name in ("on", "off"):
        parser.add_argument("--" + name, type=lambda s: int(s, 0), default=0)
    args = parser.parse_args()
    spec = json.loads(args.manifest.read_bytes())
    catalog = Catalog(*(read_snapshot(spec[k]) for k in ("old", "new", "target")),
                      spec["offers"], expected=spec["identity"])
    front = catalog.solve(on=args.on, off=args.off)
    result = front.best(args.extra)
    out = dict(catalog=catalog.identity, feasible=bool(result), work=front.work)
    if result:
        mask = result.decode(args.address)
        out.update(product=result.identity, minimum=front.products[0].worst,
                   worst=result.worst, volume=str(result.volume), mask=hex(mask),
                   address=str(result.encode(mask)))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

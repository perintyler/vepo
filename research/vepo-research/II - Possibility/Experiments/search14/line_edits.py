"""Compile a line-index consistency rule for two exact source snapshots.

This deliberately lexical observer cannot establish binding or buildability.
Use only trusted, bounded inputs. No selected code is executed or written.
"""

import argparse
import json
import re
import subprocess
from collections import defaultdict
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
from itertools import combinations

from closure import Work, ranked


_HEAD = re.compile(rb"\bfn[ \t]+([a-zA-Z_]\w*)[ \t]*\(")
_USE = re.compile(rb"\b([a-zA-Z_]\w*)[ \t]*\(")


def _lines(buf):
    parts = buf.split(b"\n")
    rows = [p + b"\n" for p in parts[:-1]]
    if parts[-1]:
        rows.append(parts[-1])
    return rows


@dataclass
class Family:
    # Blocks are (path, signed guard or 0 for constant, exact records).
    blocks: list
    locations: list
    gains: list
    clauses: tuple
    exemptions: int

    def materialize(self, mask):
        if type(mask) is not int or mask < 0 or mask >> len(self.gains):
            raise ValueError("invalid mask")
        rows = defaultdict(list)
        for path, guard, records in self.blocks:
            if not guard or bool(mask >> (abs(guard) - 1) & 1) == (guard > 0):
                rows[path].extend(records)
        return {p: b"".join(seq) for p, seq in rows.items() if seq}


def compile_family(old, new, *, whole_files=False):
    """Map path -> bytes endpoints to a binary family. Missing means zero records."""
    blocks, locations, gains = [], [], []

    def size(rows):
        return sum(bool(row.strip()) for row in rows)

    for path in sorted(old.keys() | new.keys()):
        a = _lines(old.get(path, b""))
        b = _lines(new.get(path, b""))
        if a == b:
            blocks.append((path, 0, a))
            continue
        ops = ([("replace", 0, len(a), 0, len(b))] if whole_files else
               SequenceMatcher(None, a, b, autojunk=True).get_opcodes())
        for tag, i, j, k, end in ops:
            if tag == "equal":
                blocks.append((path, 0, a[i:j]))
                continue
            if len(gains) >= 10_000:
                raise OverflowError("edit limit")
            locations.append((path, i, j, k, end))
            gains.append(size(b[k:end]) - size(a[i:j]))
            x = len(gains)
            blocks.extend(((path, -x, a[i:j]), (path, x, b[k:end])))

    # Keep occurrence multiplicity for providers. Repeated identical demands
    # with the same guard are equivalent to a single demand.
    definitions = defaultdict(list)
    for path, guard, records in blocks:
        for row in records:
            for match in _HEAD.finditer(row):
                definitions[match[1]].append((guard, path, row))
    unique = {
        name: sites for name, sites in definitions.items()
        if all(sum(sign * v >= 0 for v, _, _ in sites) <= 1 for sign in (-1, 1))
    }
    uses = defaultdict(set)
    for path, guard, records in blocks:
        for row in records:
            heads = {m.start(1) for m in _HEAD.finditer(row)}
            for m in _USE.finditer(row):
                if m[1] in unique and m.start(1) not in heads:
                    uses[m[1], path, row].add(guard)

    clauses = set()

    def add(values):
        values = set(values)
        if any(-v in values for v in values):
            return
        if not values or not min(values) < 0 < max(values):
            raise ArithmeticError("a rule excludes an endpoint")
        clauses.add(tuple(sorted(values)))
        if len(clauses) > 100_000:
            raise OverflowError("clause limit")

    for sites in unique.values():
        for (u, _, _), (v, _, _) in combinations(sites, 2):
            add((-u, -v))

    exemptions = 0
    for (name, _, _), guards in uses.items():
        sites = unique[name]
        allowed = set()
        for sign in (-1, 1):
            if any(sign * v >= 0 for v in guards):
                signatures = {(p, row) for u, p, row in sites if sign * u >= 0}
                if not signatures:
                    # An endpoint with this demand but no provider exempts it.
                    exemptions += 1
                    break
                allowed.update(signatures)
        else:
            providers = [u for u, p, row in sites if (p, row) in allowed]
            if 0 not in providers:
                for v in guards:
                    add(providers + ([-v] if v else []))
    return Family(blocks, locations, gains, tuple(sorted(clauses)), exemptions)


def read_snapshot(ref):
    """Read the pinned Rust projection with the Vepo CLI in the current repo."""
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", ref):
        raise ValueError("use a full Git or Delta ID")
    paths = subprocess.check_output(["vepo", "ls", ref, "crates"]).decode().splitlines()
    if any(not p.startswith("crates/") or ".." in p.split("/") for p in paths):
        raise ValueError("expected ordinary single-line paths under crates/")
    return {p: subprocess.check_output(["vepo", "read", ref, p])
            for p in paths if p.endswith(".rs")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--files", action="store_true")
    parser.add_argument("--locations", action="store_true")
    parser.add_argument("-k", type=int, default=1)
    for name in ("on", "off"):
        parser.add_argument("--" + name, type=lambda v: int(v, 0), default=0)
    args = parser.parse_args()
    family = compile_family(read_snapshot(args.old), read_snapshot(args.new),
                            whole_files=args.files)
    work = Work()
    winners = ranked(family.gains, family.clauses, args.k, on=args.on, off=args.off,
                     work=work)
    output = dict(old=args.old, new=args.new, whole_files=args.files,
                  edits=len(family.gains), rules=len(family.clauses),
                  exemptions=family.exemptions, work=asdict(work),
                  winners=[dict(score=s, mask=hex(m)) for s, m in winners])
    if args.locations:
        output["locations"] = family.locations
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

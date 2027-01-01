"""Order disclosures and inspect fixed Vepo panels. See VISIBILITY.md."""
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
import re
from secrets import randbelow
import subprocess
import json

from audit import Result
from portfolio import decode, full_id


@dataclass(frozen=True)
class Schedule:
    waves: tuple[tuple[str, ...], ...]
    disclosures: tuple[tuple[str, str], ...]
    value: int


def schedule(sites, requests, *, waves):
    """Maximize value of requests from a strictly earlier wave."""
    if isinstance(sites, str) or type(waves) is not int or waves < 1:
        raise ValueError("supply site names and a positive wave cap")
    names = tuple(sites)
    if not 1 <= len(names) <= 12 or any(type(s) is not str or not s for s in names):
        raise ValueError("expected 1 to 12 nonempty site names")
    names = tuple(sorted(names))
    bits = {s: 1 << i for i, s in enumerate(names)}
    if len(bits) != len(names):
        raise ValueError("duplicate site")
    edges = {}
    for (u, v), weight in requests.items():
        if u not in bits or v not in bits or u == v or type(weight) is not int or weight <= 0:
            raise ValueError("expected distinct known sites and positive integer values")
        edges[u, v] = weight
    remaining = 100_000

    @cache
    def solve(left, slots):
        nonlocal remaining
        if slots == 1:
            return 0, (left,)
        best = None
        # Positive weights permit splitting ties until all slots are used.
        first = left
        while first:
            if remaining == 0:
                raise ValueError("schedule exceeds 100000 subset transitions")
            remaining -= 1
            rest = left ^ first
            if rest.bit_count() >= slots - 1:
                value, tail = solve(rest, slots - 1)
                value += sum(w for (u, v), w in edges.items()
                             if first & bits[u] and rest & bits[v])
                if best is None or value > best[0]:
                    best = value, (first,) + tail
            first = (first - 1) & left
        return best

    value, masks = solve((1 << len(names)) - 1, min(waves, len(names)))
    groups = tuple(tuple(s for s in names if bits[s] & m) for m in masks)
    index = {s: i for i, group in enumerate(groups) for s in group}
    visible = tuple(sorted((u, v) for u, v in edges if index[u] < index[v]))
    return Schedule(groups, visible, value)


def syntax(delta, batch):
    """Named stable parse labels for ordinary nonexecutable Python paths in this Slot."""
    batch = tuple(batch)
    if (not full_id(delta) or not batch or len(set(batch)) != len(batch)
            or any(not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", path)
                   or any(s in ("", ".", "..") for s in path.split("/")) for path in batch)):
        raise ValueError("expected a saved Delta ID and literal relative Python paths")
    receipt = subprocess.run(["vepo", "syntax", "--delta", delta, "--json", *batch],
                             capture_output=True)
    expected = {name: (None, False) for name in batch}
    labels = decode(json.loads(receipt.stdout), receipt.returncode, delta, expected)
    return {name: bool(v) for name, v in labels.items()}


def execute(plan, paths, bind, inspect=syntax, *, error=0, draw=randbelow):
    """Return site -> (full revision, result). Only pass schedules made by schedule()."""
    if isinstance(paths, str):
        raise ValueError("supply a panel of paths")
    paths = tuple(paths)
    n = len(paths)
    if (n < 4 or n % 2 or any(type(s) is not str or not s for s in paths)
            or len(set(paths)) != n):
        raise ValueError("need at least four distinct names and even panel size")
    if type(error) not in (int, Fraction) or not 0 <= error <= 1:
        raise ValueError("expected an exact error cap between zero and one")
    partial = error >= Fraction(n, 2 * (n - 1))

    def choose(limit):
        j = draw(limit)
        if type(j) is not int or not 0 <= j < limit:
            raise ValueError("out-of-range draw")
        return j

    anchor = paths[choose(n)] if partial else None
    results = {}

    def check(delta, batch):
        reply = inspect(delta, batch)
        if (type(reply) is not dict or reply.keys() != set(batch)
                or any(type(k) is not str or type(v) is not bool for k, v in reply.items())):
            raise ValueError("expected one Boolean per requested path")
        return {k for k, v in reply.items() if v}

    for group in plan.waves:
        fixed = {}
        for site in group:
            prior = {u: results[u][1].batches[0] for u, v in plan.disclosures if v == site}
            delta = bind(site, prior)
            if type(delta) is not str or not full_id(delta):
                raise ValueError("bind must return a full saved Delta ID")
            fixed[site] = delta
        for site, delta in fixed.items():
            if partial:
                pool = [s for s in paths if s != anchor]
                for i in range(n // 2):
                    j = i + choose(len(pool) - i)
                    pool[i], pool[j] = pool[j], pool[i]
                first = tuple(pool[:n // 2])
                rest = (anchor, *pool[n // 2:])
            else:
                first, rest = paths, ()
            found = check(delta, first)
            batches = (first,)
            if rest and len(found) != 1:
                found.update(check(delta, rest))
                batches += (rest,)
                rest = ()
            results[site] = delta, Result(frozenset(found), frozenset(rest), batches)
    return results

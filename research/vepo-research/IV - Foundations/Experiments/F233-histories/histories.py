"""Cover outstanding local checks by budgeted integration histories. See HISTORIES.md."""
import ast
from dataclasses import dataclass
from functools import cache
import json
import re
import subprocess

from portfolio import full_id
from reads import Source


@dataclass(frozen=True)
class Need:
    present: tuple[int, ...]
    absent: tuple[int, ...]


@dataclass(frozen=True)
class Checkpoint:
    prefix: int
    requests: tuple[int, ...]


@dataclass(frozen=True)
class History:
    order: tuple[int, ...]
    checks: tuple[Checkpoint, ...]


def _indices(values, n):
    if (type(values) is not tuple or len(values) > n
            or any(type(i) is not int or not 0 <= i < n for i in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected distinct zero-based indices")
    return sum(1 << i for i in values)


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _model(requires, needs, limit):
    if (type(requires) is not tuple or not 1 <= len(requires) <= 128
            or type(needs) is not tuple or len(needs) > 12
            or type(limit) is not int or limit < 0):
        raise ValueError("expected 1..128 changes, up to 12 needs and a nonnegative limit")
    n = len(requires)
    parents = [_indices(v, n) for v in requires]
    pending = (1 << n) - 1
    topo = []
    closure = [0] * n
    while pending:
        i = next((i for i in _bits(pending) if not parents[i] & pending), None)
        if i is None:
            raise ValueError("cyclic prerequisites")
        closure[i] = 1 << i
        for j in requires[i]:
            closure[i] |= closure[j]
        topo.append(i)
        pending ^= 1 << i

    patterns = []
    for need in needs:
        if type(need) is not Need:
            raise ValueError("expected a Need")
        down = 0
        for i in _bits(_indices(need.present, n)):
            down |= closure[i]
        avoid = _indices(need.absent, n)
        if down & avoid:
            raise ValueError("unreachable request")
        patterns.append((down, avoid))
    return topo, patterns


def plan(requires, needs, limit):
    """Return optimal histories, or None if the replay cap is infeasible."""
    topo, patterns = _model(requires, needs, limit)
    m = len(needs)
    incoming = [sum(1 << i for i, (_, b) in enumerate(patterns) if b & a)
                for a, _ in patterns]

    @cache
    def levels(mask):
        groups = []
        while mask:
            ready = sum(1 << i for i in _bits(mask) if not incoming[i] & mask)
            if not ready:
                return None
            groups.append(ready)
            mask ^= ready
        return tuple(groups)

    @cache
    def solve(left, slots):
        if not left:
            return 0, ()
        if slots == 0:
            return None
        best = None
        anchor = left & -left
        group = left
        while group:
            if group & anchor and (layers := levels(group)) is not None:
                tail = solve(left ^ group, slots - 1)
                if tail is not None:
                    candidate = len(layers) + tail[0], (group,) + tail[1]
                    if best is None or candidate < best:
                        best = candidate
            if slots == 1:
                break
            group = (group - 1) & left
        return best

    solution = solve((1 << m) - 1, min(limit, m))
    if solution is None:
        return None
    histories = []
    for group in solution[1]:
        order = []
        checks = []
        state = 0
        for level in levels(group):
            target = state
            for i in _bits(level):
                target |= patterns[i][0]
            order.extend(i for i in topo if (target ^ state) >> i & 1)
            checks.append(Checkpoint(len(order), tuple(_bits(level))))
            state = target
        order.extend(i for i in topo if not state >> i & 1)
        histories.append(History(tuple(order), tuple(checks)))
    return tuple(histories)


def verify(requires, needs, limit, histories):
    """Check reachability and unique assignment directly. Return inspection count."""
    _model(requires, needs, limit)
    n, m = len(requires), len(needs)
    if type(histories) is not tuple or len(histories) > min(limit, m):
        raise ValueError("invalid number of histories")
    seen = set()
    count = 0
    for h in histories:
        if (type(h) is not History or _indices(h.order, n) != (1 << n) - 1
                or type(h.checks) is not tuple or not 1 <= len(h.checks) <= m):
            raise ValueError("expected a complete history with checkpoints")
        applied = set()
        for i in h.order:
            if not applied.issuperset(requires[i]):
                raise ValueError("illegal change order")
            applied.add(i)
        prev = -1
        for c in h.checks:
            if (type(c) is not Checkpoint or type(c.prefix) is not int
                    or not prev < c.prefix <= n or not _indices(c.requests, m)):
                raise ValueError("invalid checkpoint")
            prev = c.prefix
            count += 1
            active = set(h.order[:c.prefix])
            for i in c.requests:
                if (i in seen or not active.issuperset(needs[i].present)
                        or not active.isdisjoint(needs[i].absent)):
                    raise ValueError("duplicated or unsatisfied request")
                seen.add(i)
    if len(seen) != m:
        raise ValueError("missing request")
    return count


def _names(source):
    receipt = json.loads(subprocess.check_output(
        ["vepo", "read", source.delta, source.path, "--json"]))
    if (type(receipt) is not dict or receipt.get("delta_id") != source.delta
            or receipt.get("path") != source.path or receipt.get("executable") is not False
            or type(receipt.get("content")) is not str):
        raise ValueError("expected a pinned nonexecutable source")
    tree = ast.parse(receipt["content"], filename=source.path)
    return frozenset(node.name for node in tree.body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                     and not node.name.startswith("_"))


def collisions(requires, needs, limit, histories, alternatives):
    """Audit shared public definition names on the requested virtual projections."""
    verify(requires, needs, limit, histories)
    if type(alternatives) is not tuple or len(alternatives) != len(requires):
        raise ValueError("expected one alternative pair per change")
    for pair in alternatives:
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError("expected before and after sources")
        for s in pair:
            if (type(s) is not Source or type(s.delta) is not str or not full_id(s.delta)
                    or type(s.path) is not str or len(s.path) > 1024
                    or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                    or any(v in ("", ".", "..") for v in s.path.split("/"))):
                raise ValueError("expected a saved ID and a literal Python path")
    fetch = cache(_names)
    results = [None] * len(needs)
    for h in histories:
        for c in h.checks:
            active = set(h.order[:c.prefix])
            for i in c.requests:
                names = set()
                shared = set()
                for slot in needs[i].present + needs[i].absent:
                    current = fetch(alternatives[slot][int(slot in active)])
                    shared.update(names & current)
                    names.update(current)
                results[i] = tuple(sorted(shared))
    return tuple(results)

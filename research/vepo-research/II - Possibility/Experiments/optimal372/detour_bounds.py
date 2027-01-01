"""Independent lower witnesses and helper-pattern coverage for two-file routes."""

from collections import defaultdict
import json
from pathlib import Path

from detour import valid
from migration_check import require
from splice_proof import files


WITNESSES = Path(__file__).with_name("obstructions.json")
GATES = ((1024, 952), (1616, 1622))
CYCLES = ((1608, 1787, 1651), (1550, 1616, 1649, 1426))


def closure(clauses, seed, work):
    """Consequences for every model satisfying all seed literals."""
    facts = set(seed)
    require(all(-x not in facts for x in facts))
    while True:
        n = len(facts)
        for row in clauses:
            work.charge("units", len(row))
            if not facts.intersection(row):
                live = [x for x in row if -x not in facts]
                require(live)
                if len(live) == 1:
                    facts.add(live[0])
        if len(facts) == n:
            return facts


def patterns(clauses, signed, work):
    """Bit m represents the assignment with noncanonical positions m."""
    require(0 < len(signed) <= 11 and len(set(map(abs, signed))) == len(signed))
    width = 1 << len(signed)
    all_bits = (1 << width) - 1
    facts = defaultdict(int)
    for j, x in enumerate(signed):
        facts[x] = all_bits // ((1 << (1 << j)) + 1)
        facts[-x] = all_bits ^ facts[x]
    bad = 0
    changed = True
    while changed:
        changed = False
        for row in clauses:
            work.charge("pattern_reads", len(row))
            prefix = [all_bits]
            for x in row:
                prefix.append(prefix[-1] & facts[-x])
            bad |= prefix[-1]
            suffix = all_bits
            for i in reversed(range(len(row))):
                x = row[i]
                forced = prefix[i] & suffix & ~bad
                if forced & ~facts[x]:
                    facts[x] |= forced
                    bad |= facts[x] & facts[-x]
                    changed = True
                suffix &= facts[-x]
    return [frozenset(abs(x) for j, x in enumerate(signed) if m >> j & 1)
            for m in range(width) if not bad >> m & 1]


def pool(cycle, rules, labels, a, b):
    """Without a temporary guard all cycle bits would have to move together."""
    require(set(cycle) <= b-a and files(cycle, labels) > 2)
    guards = set()
    for u, v in zip(cycle, cycle[1:] + cycle[:1]):
        choices = [r for r in rules if -u in r and v in r]
        require(choices)
        outside = set(min(choices, key=len)) - {-u, v}
        require(all((abs(x) in s) != (x > 0) for x in outside for s in (a, b)))
        guards.update(map(abs, outside))
    require(guards)
    return guards


def decode(raw, ids):
    require(type(raw) is str and 0 < len(raw) <= 600)
    mask = int(raw, 16)
    model = {v for v in ids if (mask >> v) & 1}
    require(mask == sum(1 << v for v in model))
    return model


def lower(router, work):
    """Count distinct required representatives. Each costs at least one switch."""
    pairs = json.loads(WITNESSES.read_bytes())
    require(len(pairs) == 5)
    implications = {}
    for u, v in GATES:
        require((-u, v) in router.rules and files((u, v), router.labels) > 2)
        implications[u, v] = closure(router.rules, {-u, v}, work)
    mandatory = set()
    bounds = []
    for left, right in pairs:
        x, y = (decode(text, router.rep) for text in (left, right))
        a, b = ({router.rep[i] for i in state} for state in (x, y))
        for state, reduced in ((x, a), (y, b)):
            require(valid(state, router.clauses) and router.expand(reduced) == state)
            require(valid(reduced, router.rules))
        forced = set()
        for (u, v), facts in implications.items():
            if {u, v} <= b-a:
                forced.update(abs(t) for t in facts if all((abs(t) in s) != (t > 0)
                                                          for s in (a, b)))
        mandatory.update(forced)
        bounds.append(len(forced))
    # The last pair also has two disjoint conditional cycles.
    occupied = set(mandatory)
    for cycle in CYCLES:
        guards = pool(cycle, router.rules, router.labels, a, b)
        require(not occupied & guards)
        occupied.update(guards)
    bounds[-1] += len(CYCLES)
    return len(mandatory) + len(CYCLES), max(bounds), (x, y)

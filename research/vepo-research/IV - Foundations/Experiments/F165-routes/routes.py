"""Schedule state-dependent inspections on saved revisions. See ROUTES.md."""
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
import re

from portfolio import full_id
from reads import Source
from visibility import syntax


@dataclass(frozen=True)
class Stage:
    parent: int
    outputs: int
    price: int = 1


@dataclass(frozen=True)
class Choice:
    source: Source
    clean: int
    faulty: int


@dataclass(frozen=True)
class Schedule:
    labels: tuple[int, ...]
    maximum: int


@dataclass(frozen=True)
class Trace:
    schedule: Schedule
    batches: tuple[tuple[tuple[int, int], ...], ...]
    states: tuple[int, ...]
    spent: int


def _integer(x, low, high):
    if type(x) is not int or not low <= x <= high:
        raise ValueError(f"expected an integer in [{low}, {high}]")


def _validate(stages, rounds):
    if type(stages) is not tuple or not 1 <= len(stages) <= 64:
        raise ValueError("expected 1 to 64 stages in a tuple")
    _integer(rounds, 1, len(stages))
    for i, s in enumerate(stages):
        if type(s) is not Stage:
            raise ValueError("expected Stage records")
        _integer(s.parent, 0 if i else -1, i - 1)
        _integer(s.outputs, 2, 256)
        _integer(s.price, 1, 10**12)


def _chain(stages, rounds):
    widths = (1,) + tuple(s.outputs for s in stages[:-1])

    @cache
    def visit(lo, hi, waves):
        if lo == hi:
            return 0, ()
        if not waves:
            return float("inf"), ()
        best = None
        width = widths[lo]
        for i in range(lo, hi):
            width = min(width, widths[i])
            left, a = visit(lo, i, waves - 1)
            right, b = visit(i + 1, hi, waves)
            total = left + width * stages[i].price + right
            if best is None or total < best[0]:
                best = total, a + (waves,) + b
        return best

    price, labels = visit(0, len(stages), rounds)
    visit.cache_clear()
    return Schedule(labels, price)


def plan(stages, rounds):
    """Minimize worst cost over fixed wave assignments."""
    _validate(stages, rounds)
    if all(s.parent == i - 1 for i, s in enumerate(stages)):
        return _chain(stages, rounds)

    children = [[] for _ in stages]
    for i, s in enumerate(stages[1:], 1):
        children[s.parent].append(i)
    remaining = 300_000

    def advance(widths, wave, size):
        return (size,) * wave + tuple(min(size, w) for w in widths[wave:])

    @cache
    def visit(i, widths):
        nonlocal remaining
        s = stages[i]
        best = None
        for wave, width in enumerate(widths, 1):
            # At equal present cost, earlier disclosure can only help descendants.
            if wave > 1 and width == widths[wave - 2]:
                continue
            remaining -= 1 + len(children[i])
            if remaining < 0:
                raise ValueError("tree exceeds planning limit")
            after = advance(widths, wave, s.outputs)
            price = width * s.price + sum(visit(j, after)[0] for j in children[i])
            if best is None or price < best[0]:
                best = price, wave
        return best

    labels = [0] * len(stages)

    def record(i, widths):
        price, wave = visit(i, widths)
        labels[i] = wave
        after = advance(widths, wave, stages[i].outputs)
        for j in children[i]:
            record(j, after)
        return price

    try:
        maximum = record(0, (1,) * rounds)
        return Schedule(tuple(labels), maximum)
    finally:
        visit.cache_clear()


def run(stages, rounds, budget, ask):
    """Call ask on each nonempty wave. Keys are (stage index, input state)."""
    schedule = plan(stages, rounds)
    _integer(budget, 0, 64 * 256 * 10**12)
    if schedule.maximum > budget:
        raise ValueError("maximum price exceeds budget")
    answers = {}
    batches = []
    spent = 0
    for wave in sorted(set(schedule.labels)):
        possible = []
        requests = []
        for i, s in enumerate(stages):
            inputs = possible[s.parent] if i else (0,)
            label = schedule.labels[i]
            if label == wave:
                requests.extend((i, x) for x in sorted(inputs))
            if label < wave:
                possible.append({answers[i, x] for x in inputs})
            else:
                possible.append(range(s.outputs))
        batch = tuple(requests)
        spent += sum(stages[i].price for i, x in batch)
        if spent > schedule.maximum:
            raise RuntimeError("schedule price invariant failed")
        reply = ask(batch)
        if (type(reply) is not dict or len(reply) != len(batch)
                or any(type(k) is not tuple or len(k) != 2
                       or any(type(x) is not int for x in k) for k in reply)
                or reply.keys() != set(batch)):
            raise ValueError("expected exactly the requested entries")
        for i, x in batch:
            y = reply[i, x]
            _integer(y, 0, stages[i].outputs - 1)
            answers[i, x] = y
        batches.append(batch)
    states = []
    for i, s in enumerate(stages):
        states.append(answers[i, states[s.parent] if i else 0])
    return Trace(schedule, tuple(batches), tuple(states), spent)


def inspect_tree(stages, menus, rounds, budget, inspect=syntax):
    """Map each entry to one immutable syntax target and its two outcomes."""
    _validate(stages, rounds)
    if type(menus) is not tuple or len(menus) != len(stages):
        raise ValueError("expected one menu per stage")
    for i, (stage, menu) in enumerate(zip(stages, menus)):
        if type(menu) is not tuple or len(menu) != (stages[stage.parent].outputs if i else 1):
            raise ValueError("wrong menu size")
        for item in menu:
            if type(item) is not Choice or type(item.source) is not Source:
                raise ValueError("expected choices with saved sources")
            s = item.source
            if (type(s.delta) is not str or not full_id(s.delta)
                    or type(s.path) is not str or len(s.path) > 1024
                    or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                    or any(x in ("", ".", "..") for x in s.path.split("/"))):
                raise ValueError("expected full IDs and literal Python paths")
            _integer(item.clean, 0, stage.outputs - 1)
            _integer(item.faulty, 0, stage.outputs - 1)

    seen = {}

    def ask(batch):
        groups = defaultdict(dict)
        for i, x in batch:
            s = menus[i][x].source
            if s not in seen:
                groups[s.delta][s.path] = None
        for delta, paths in groups.items():
            names = tuple(paths)
            for start in range(0, len(names), 64):
                part = names[start:start + 64]
                bits = inspect(delta, part)
                if (type(bits) is not dict or bits.keys() != set(part)
                        or any(type(k) is not str or type(v) is not bool
                               for k, v in bits.items())):
                    raise ValueError("expected a Boolean per path")
                for name in part:
                    seen[Source(delta, name)] = bits[name]
        result = {}
        for i, x in batch:
            item = menus[i][x]
            result[i, x] = item.faulty if seen[item.source] else item.clean
        return result

    return run(stages, rounds, budget, ask)

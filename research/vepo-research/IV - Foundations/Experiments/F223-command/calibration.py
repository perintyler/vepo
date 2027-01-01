"""Budgeted resampling on ordered saved source names. See CALIBRATION.md."""
from dataclasses import dataclass
from math import comb
import re

from portfolio import full_id
from reads import Source


@dataclass(frozen=True)
class Stage:
    size: int
    keep: int
    repetitions: int
    bits: int


@dataclass(frozen=True)
class Plan:
    stages: tuple[Stage, ...]
    trials: int
    observations: int
    bits: int


@dataclass(frozen=True)
class Result:
    estimate: Source
    plan: Plan
    commands: str


def plan(n, width, bits, inverse_gap):
    """Minimize trials within the first-cut then halving family."""
    if (any(type(x) is not int for x in (n, width, bits, inverse_gap))
            or not 2 <= n <= 512 or not 1 <= width <= n
            or not 0 <= bits <= 4096 or not 2 <= inverse_gap <= 128):
        raise ValueError("invalid count, panel width, command budget or inverse gap")

    def build(keep):
        s = n
        stages = []
        trials = observations = length = 0
        while s > 1:
            j = len(stages)
            scale = (8 * (j + 1) * (j + 2) * (s + keep) + keep - 1) // keep
            q = 8 * inverse_gap**2 * (scale - 1).bit_length()
            packet = 0 if keep == 1 else (comb(s, keep) - 1).bit_length()
            length += packet
            if length > bits:
                return None
            stages.append(Stage(s, keep, q, packet))
            trials += q * ((s + width - 1) // width)
            observations += q * s
            s = keep
            keep = 1 if s <= width else (s + 1) // 2
        return Plan(tuple(stages), trials, observations, length)

    choices = (build(k) for k in range(1, n))
    return min((p for p in choices if p is not None),
               key=lambda p: (p.trials, p.bits, p.observations))


def _encode(positions, bits):
    rank = sum(comb(x, j) for j, x in enumerate(positions, 1))
    return format(rank, f"0{bits}b")


def _decode(stage, packet):
    rank = int(packet, 2)
    s = stage.size
    if rank >= comb(s, stage.keep):
        raise ValueError("unused subset rank")
    chosen = []
    for j in range(stage.keep, 0, -1):
        while comb(s - 1, j) > rank:
            s -= 1
        s -= 1
        chosen.append(s)
        rank -= comb(s, j)
    return reversed(chosen)


def _prepare(sources, width, bits, inverse_gap):
    if type(sources) is not tuple:
        raise ValueError("expected a tuple of saved sources")
    p = plan(len(sources), width, bits, inverse_gap)
    for s in sources:
        if (type(s) is not Source or type(s.delta) is not str or not full_id(s.delta)
                or type(s.path) is not str or len(s.path) > 1024
                or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                or any(v in ("", ".", "..") for v in s.path.split("/"))):
            raise ValueError("expected a saved ID and a literal Python path")
    if len(set(sources)) != len(sources):
        raise ValueError("expected distinct sources")
    return p


def _panels(active, width):
    for i in range(0, len(active), width):
        yield active[i:i + width]


def run(sources, width, bits, inverse_gap, observe):
    """Call observe(panel, repetitions) for aligned counts of positive signs."""
    p = _prepare(sources, width, bits, inverse_gap)
    active = sources
    stream = []
    for stage in p.stages:
        counts = []
        for panel in _panels(active, width):
            row = observe(panel, stage.repetitions)
            if (type(row) is not tuple or len(row) != len(panel)
                    or any(type(x) is not int or not 0 <= x <= stage.repetitions
                           for x in row)):
                raise ValueError("expected one valid count per source")
            counts.extend(row)
        order = sorted(range(stage.size), key=counts.__getitem__, reverse=True)
        if stage.keep == 1:
            return Result(active[order[0]], p, "".join(stream))
        packet = _encode(sorted(order[:stage.keep]), stage.bits)
        stream.append(packet)
        active = tuple(active[i] for i in _decode(stage, packet))


def replay(sources, width, bits, inverse_gap, commands):
    """Rebuild the ordered (panel, repetitions) calls without the outcomes."""
    p = _prepare(sources, width, bits, inverse_gap)
    if (type(commands) is not str or len(commands) != p.bits
            or not re.fullmatch("[01]*", commands)):
        raise ValueError("invalid command stream")
    active = sources
    calls = []
    pos = 0
    for stage in p.stages:
        calls.extend((panel, stage.repetitions) for panel in _panels(active, width))
        if stage.bits:
            packet = commands[pos:pos + stage.bits]
            active = tuple(active[i] for i in _decode(stage, packet))
            pos += stage.bits
    return tuple(calls)

"""Find a standalone earlier landing, preserving the order of all other changes."""

from dataclasses import dataclass

PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"


@dataclass(frozen=True)
class Plan:
    positions: tuple[int, ...]  # Number of predecessors, including the unchanged option.
    batches: tuple[tuple[int, ...], ...]  # Most cuts for the first feasible position.


def reachable(states, indices, cap, usable):
    """Scan away from a required endpoint. Once a gap is too wide it cannot shrink."""
    last = None
    for index in indices:
        if last is not None and abs(index - last) > cap:
            break
        if states[index] in usable:
            yield index
            last = index
        elif last is None:
            break


def plan(before, after, target, cap, assume_missing=False):
    """before[k] grades changes 1..k. after[k] grades the first k others plus target.

    Only the old prefixes strictly before target are needed. IDs are one-based.
    """
    if not (1 <= target <= len(after) and len(before) == target and cap >= 1):
        raise ValueError("inconsistent stack size, target or cap")
    if any(s not in (PASS, FAIL, UNKNOWN) for row in (before, after) for s in row):
        raise ValueError("unrecognized result")
    usable = {PASS, UNKNOWN} if assume_missing else {PASS}
    left = list(reachable(before, range(target), cap, usable))
    right = list(reachable(after, reversed(range(len(after))), cap, usable))
    suffix = set(right)
    positions = tuple(k for k in left if k in suffix)
    if not positions:
        return Plan((), ())

    k = positions[0]
    order = list(range(1, len(after) + 1))
    order.insert(k, order.pop(target - 1))
    cuts = [i for i in left if i <= k] + [i + 1 for i in reversed(right) if i >= k]
    batches = tuple(tuple(order[a:b]) for a, b in zip(cuts, cuts[1:]))
    return Plan(positions, batches)

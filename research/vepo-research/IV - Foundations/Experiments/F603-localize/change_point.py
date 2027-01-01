"""Plan comparison-only localization of a single change on a saved history."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Wave:
    comparisons: int
    endpoints: int
    span: int


@dataclass(frozen=True)
class Trace:
    history: tuple[str, ...]
    index: int
    batches: tuple[tuple[tuple[int, int, bool], ...], ...]


def _validate(history, waves):
    if (type(history) is not tuple or len(history) < 2
            or any(type(x) is not str or not re.fullmatch("[0-9a-f]{64}", x)
                   for x in history)
            or len(set(history)) != len(history)):
        raise ValueError("expected distinct full Delta IDs in order")
    _limits(waves)


def _limits(waves):
    if (type(waves) is not tuple
            or any(type(w) is not Wave or any(type(v) is not int or v < 1
                   for v in (w.comparisons, w.endpoints, w.span))
                   or w.endpoints < 2 for w in waves)):
        raise ValueError("invalid comparison, endpoint or span allowance")


def _sizes(w, c):
    b = min(w.comparisons, w.endpoints - 1)
    k = min(b - 1, w.endpoints - b - 1)
    t = min(c, w.span)
    a = min(c, w.span - t)
    return b, k, t, a, min(c, w.span - t - a)


def _suffix(waves):
    suffix = [1]
    for w in reversed(waves):
        c = suffix[-1]
        b, k, t, a, x = _sizes(w, c)
        odd = min(b // 2, k)
        suffix.append(c + b*t + odd*a + (k-odd)*x)
    return suffix


def capacity(waves):
    """Maximum number of transitions, one fewer than the snapshot count."""
    _limits(waves)
    return _suffix(waves)[-1]


def _blocks(w, c, lo, hi):
    b, k, t, a, x = _sizes(w, c)
    for i in range(b):
        end = min(lo + t, hi)
        yield (i,), lo, end
        lo = end
        if lo == hi:
            return
        # Edge i+1. Use odd edges first, then even ones.
        rank = i // 2 + (b // 2 if i % 2 else 0)
        width = x if i % 2 else a
        if i+1 < b and rank < k and width:
            end = min(lo + width, hi)
            yield (i, i+1), lo, end
            lo = end
            if lo == hi:
                return
    yield (), lo, hi


def locate(history, waves, different):
    """Compare immutable ID pairs in batches under the promise in CHANGE_POINT.md."""
    _validate(history, waves)
    lo, hi = 0, len(history) - 1
    suffix = _suffix(waves)
    if hi > suffix.pop():
        raise ValueError("history exceeds comparison capacity")
    batches = []
    for w in waves:
        c = suffix.pop()
        if hi - lo <= c:
            batches.append(())
            continue

        blocks = {}
        pairs = {}
        for signature, start, end in _blocks(w, c, lo, hi):
            blocks[signature] = start, end
            for i in signature:
                pairs[i] = (pairs[i][0] if i in pairs else start), end
        request = tuple((history[a], history[z]) for a, z in pairs.values())
        flags = different(request)
        if (type(flags) is not tuple or len(flags) != len(request)
                or any(type(v) is not bool for v in flags)):
            raise ValueError("expected one boolean per comparison")
        hit = tuple(i for i, v in zip(pairs, flags) if v)
        if hit not in blocks:
            raise ValueError("answers incompatible with a single change")
        lo, hi = blocks[hit]
        batches.append(tuple((a, z, v) for (a, z), v in zip(pairs.values(), flags)))
    return Trace(history, lo, tuple(batches))


def audit(history, waves, trace):
    """Check the stated evidence and limits independently of the planning rule."""
    _validate(history, waves)
    if (type(trace) is not Trace or trace.history != history or type(trace.index) is not int
            or type(trace.batches) is not tuple or len(trace.batches) != len(waves)):
        raise ValueError("wrong history or trace format")

    # Start with one violation everywhere for each positive answer.
    # On its interval remove that violation. Negative answers add one there.
    delta = [0] * len(history)
    for w, batch in zip(waves, trace.batches):
        if type(batch) is not tuple or len(batch) > w.comparisons:
            raise ValueError("invalid batch or excessive comparisons")
        seen = set()
        for entry in batch:
            if type(entry) is not tuple or len(entry) != 3:
                raise ValueError("malformed comparison")
            a, z, v = entry
            if (type(a) is not int or type(z) is not int or type(v) is not bool
                    or not 0 <= a < z < len(history) or z-a > w.span):
                raise ValueError("invalid endpoints, span or answer")
            seen.update((a, z))
            if v:
                delta[0] += 1
            delta[a] += -1 if v else 1
            delta[z] += 1 if v else -1
        if len(seen) > w.endpoints:
            raise ValueError("too many distinct snapshots")

    violations = 0
    found = None
    for i in range(len(history)-1):
        violations += delta[i]
        if not violations:
            if found is not None:
                raise ValueError("ambiguous change location")
            found = i
    if found is None or found != trace.index:
        raise ValueError("unsupported change location")
    return history[found], history[found+1]

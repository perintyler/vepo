"""Plan two batches of snapshot comparisons and check the pilot forecast."""

from dataclasses import dataclass

from anchor_audit import _anchors, _edges, request


@dataclass(frozen=True)
class Forecast:
    anchors: tuple[int, ...]
    follow_up: tuple[tuple[str, str], ...]
    minimum_faults: int | None
    variable: tuple[int, ...]
    predicted_status: str


def _diagnosis(values, labels, faults):
    n = len(values)
    target = n - faults
    possible = set()
    mandatory = set(range(n))
    best = 0
    for first in range(faults + 1):
        # No hidden change is possible if both original extremes survive.
        end = n
        if first == 0 and (values[0] ^ values[-1]).bit_count() != labels:
            end -= 1
        masks = [x ^ values[first] for x in values]
        prefix = [0] * end
        prefix[first] = 1
        for j in range(first + 1, end):
            for i in range(max(first, j - faults - 1), j):
                if prefix[i] and not masks[i] & ~masks[j]:
                    prefix[j] = max(prefix[j], prefix[i] + 1)
        length = max(prefix)
        if length < target:
            continue
        best = max(length, best)
        suffix = [1] * end
        ranks = {}
        for i in range(end - 1, first - 1, -1):
            for j in range(i + 1, min(end, i + faults + 2)):
                if not masks[i] & ~masks[j]:
                    suffix[i] = max(suffix[i], suffix[j] + 1)
            if prefix[i] and prefix[i] + suffix[i] - 1 >= target:
                possible.add(i)
                ranks.setdefault(prefix[i], []).append(i)
        if length > target:
            # A path with spare survivors permits dropping any one of them.
            mandatory.clear()
        else:
            mandatory.intersection_update(v[0] for v in ranks.values() if len(v) == 1)
    return (n - best if best else None,
            tuple(i for i in range(n) if i in possible and i not in mandatory))


def _check_masks(answers, count, labels):
    if (type(answers) is not tuple or len(answers) != count
            or any(type(x) is not int or x < 0 or x.bit_length() > labels for x in answers)):
        raise ValueError("expected one in-range mask per comparison")


def _values(pilot, answers):
    return answers[:pilot] + (0,) + answers[pilot:]


def plan(history, pilot, answers, *, labels, faults, stars, max_work):
    """Use answers in request(history, (pilot,)) order to select remaining stars."""
    _anchors(history, (pilot,))
    n = len(history)
    if (type(labels) is not int or labels < 1 or type(faults) is not int
            or type(stars) is not int or not 0 <= faults < stars <= n - faults - 2):
        raise ValueError("require positive label count and f < stars <= n-f-2")
    pairs = stars * n - stars * (stars + 1) // 2
    work = n * (faults + 1) * (2 * (faults + 1) + 8) + 2 * pairs
    if type(max_work) is not int or max_work < work:
        raise ValueError("pilot allowance exceeded")
    _check_masks(answers, n - 1, labels)
    minimum, variable = _diagnosis(_values(pilot, answers), labels, faults)
    choices = dict.fromkeys((pilot, *variable, *range(n)))
    anchors = tuple(choices)[:stars]
    follow_up = request(history, anchors)[n - 1:]
    status = "inconsistent" if minimum is None else (
        "complete" if set(variable).issubset(anchors) else "open")
    return Forecast(anchors, follow_up, minimum, variable, status)


def assess(history, pilot, answers, follow_up_answers, *, labels, faults, stars, max_work):
    """Return complete, open, inconsistent or diverged. No forecast is trusted."""
    forecast = plan(history, pilot, answers, labels=labels, faults=faults,
                    stars=stars, max_work=max_work)
    _check_masks(follow_up_answers, len(forecast.follow_up), labels)
    values = _values(pilot, answers)
    edges = _edges(len(history), forecast.anchors)
    for _ in answers:
        next(edges)
    if any(x != values[i] ^ values[j]
           for x, (i, j) in zip(follow_up_answers, edges, strict=True)):
        return "diverged"
    return forecast.predicted_status

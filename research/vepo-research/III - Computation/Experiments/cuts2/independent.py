#!/usr/bin/env python3.13
from collections import Counter
from datetime import UTC, datetime
from itertools import permutations, product


def residency_optimum(revisions, sizes, rewards, byte_limit, entry_limit, boundary_only):
    item_count = len(sizes)
    feasible = set()
    for resident in range(1 << item_count):
        if resident.bit_count() <= entry_limit and sum(
            size for item, size in enumerate(sizes) if resident & (1 << item)
        ) <= byte_limit:
            feasible.add(resident)

    scores = {0: 0}
    for revision in revisions:
        for index, item in enumerate(revision):
            item_bit = 1 << item
            check_capacity = not boundary_only or index == len(revision) - 1
            next_scores = {}
            for resident, score in scores.items():
                value = score + (rewards[item] if resident & item_bit else 0)
                available = resident | item_bit
                retained = available
                while True:
                    if not check_capacity or retained in feasible:
                        next_scores[retained] = max(value, next_scores.get(retained, value))
                    if retained == 0:
                        break
                    retained = (retained - 1) & available
            scores = next_scores
    return max(scores.values())


def interval_optima(revisions, sizes, rewards, byte_limit, entry_limit):
    previous = {}
    intervals = []
    boundary_cuts = set()
    position = 0
    for revision in revisions:
        for item in revision:
            if item in previous:
                intervals.append((previous[item], position, item))
            previous[item] = position
            position += 1
        boundary_cuts.add(position - 1)

    ordered = relaxed = 0
    for include in product((False, True), repeat=len(intervals)):
        chosen = [interval for keep, interval in zip(include, intervals) if keep]
        reward = sum(rewards[item] for _, _, item in chosen)
        violated = set()
        for cut in range(position - 1):
            occupants = [item for start, end, item in chosen if start <= cut < end]
            if len(occupants) > entry_limit or sum(sizes[item] for item in occupants) > byte_limit:
                violated.add(cut)
        if not violated:
            ordered = max(ordered, reward)
        if violated.isdisjoint(boundary_cuts):
            relaxed = max(relaxed, reward)
    return ordered, relaxed


def verify(revisions, sizes, rewards, byte_limit, entry_limit):
    result = tuple(
        residency_optimum(revisions, sizes, rewards, byte_limit, entry_limit, boundary_only)
        for boundary_only in (False, True)
    )
    interval_result = interval_optima(revisions, sizes, rewards, byte_limit, entry_limit)
    if result != interval_result:
        raise AssertionError((revisions, sizes, rewards, byte_limit, entry_limit, result, interval_result))
    return result


def small_traces():
    revisions = tuple(
        revision
        for length in (1, 2, 3)
        for revision in permutations(range(3), length)
    )

    def extend(prefix, requests_left):
        if prefix:
            yield prefix
        if len(prefix) == 5:
            return
        for revision in revisions:
            if len(revision) <= requests_left:
                yield from extend((*prefix, revision), requests_left - len(revision))

    yield from extend((), 6)


def main():
    print(f"UTC {datetime.now(UTC).isoformat(timespec='seconds')}", flush=True)
    example = ((0,), (1, 4, 0), (2, 1), (3, 2, 4), (3,))
    assert verify(example, (3, 2, 2, 3, 1), (1,) * 5, 3, 2) == (2, 5)
    print("canonical witness ordered=2 relaxed=5")

    small_count = 0
    for revisions in small_traces():
        ordered, relaxed = verify(revisions, (1, 2, 3), (1, 2, 4), 3, 2)
        assert 2 * ordered >= relaxed, (revisions, ordered, relaxed)
        small_count += 1
    print(f"small traces={small_count} half-bound violations=0")

    outcomes = Counter()
    for revisions in product(*(tuple(permutations(revision)) for revision in example)):
        for sizes in product((1, 2, 3), repeat=5):
            outcomes[verify(revisions, sizes, (1,) * 5, 3, 2)] += 1
    violations = {pair: count for pair, count in outcomes.items() if 2 * pair[0] < pair[1]}
    assert violations and set(violations) == {(2, 5)}, violations
    assert small_count + sum(outcomes.values()) + 1 <= 100_000
    print(f"five-interval cases={sum(outcomes.values())} half-bound violations={sum(violations.values())}")
    print(f"violating (ordered, relaxed) counts={violations}")
    print(f"evaluator agreements={small_count + sum(outcomes.values()) + 1}")


if __name__ == "__main__":
    main()

"""Exhaustive four-change reference. Run with Python 3.10+."""
from itertools import permutations, product
from planner import plan


def shapes(target, cap):
    # Generate every permutation and partition. Keep every legal candidate,
    # recording the exact subsets whose verdicts it needs.
    ids = (1, 2, 3, 4)
    for order in permutations(ids):
        k = order.index(target)
        rest = tuple(i for i in order if i != target)
        if k >= target or tuple(sorted(rest)) != rest:
            continue
        for flags in product((False, True), repeat=3):
            batches, checkpoints = [], [frozenset()]
            start = 0
            for end, split in enumerate((*flags, True), 1):
                if split:
                    batches.append(order[start:end])
                    checkpoints.append(frozenset(order[:end]))
                    start = end
            if (target,) in batches and max(map(len, batches)) <= cap:
                yield k, tuple(batches), checkpoints


def main():
    cases = 0
    for t in range(1, 5):
        partitions = {c: list(shapes(t, c)) for c in (1, 2, 3)}
        subsets = sorted({s for _, _, checks in partitions[1] for s in checks},
                         key=lambda s: tuple(sorted(s)))
        others = [j for j in range(1, 5) if j != t]
        for labels in product(("pass", "fail", "unknown"), repeat=len(subsets)):
            grades = dict(zip(subsets, labels))
            before = [grades[frozenset(others[:k])] for k in range(t)]
            after = [grades[frozenset([t] + others[:k])] for k in range(4)]
            for optimistic in (False, True):
                valid = {s for s, r in grades.items()
                         if r == "pass" or (optimistic and r == "unknown")}
                for cap, choices in partitions.items():
                    # For each position, prefer the legal partition with most cuts.
                    best = {}
                    for k, batches, checks in choices:
                        if all(s in valid for s in checks) and len(batches) > len(best.get(k, ())):
                            best[k] = batches
                    answer = plan(before, after, t, cap, optimistic)
                    expected = (tuple(sorted(best)), best[min(best)] if best else ())
                    assert (answer.positions, answer.batches) == expected, (
                        grades, t, cap, optimistic, answer, expected)
                    cases += 1
    print(f"PASS. {cases} comparisons for four changes. All positions and earliest partitions agree.")


if __name__ == "__main__":
    main()

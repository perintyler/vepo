"""Exhaustively test the marked-transition rule using column multiplicities."""

from collections import deque
from itertools import combinations, product

WIDTH = 3


def normalize(rows, labels):
    return tuple(sorted(
        sum(1 << row for row, mask in enumerate(rows) if mask & (1 << label))
        for label in range(labels)
    ))


def configurations(labels):
    pairs = [sum(1 << label for label in pair)
             for pair in combinations(range(labels), 2)]
    return [sorted({normalize(rows, labels)
                    for rows in product(pairs, repeat=width)})
            for width in range(WIDTH + 1)]


def successors(old, candidates, kept, mark, counts):
    old_keep = sum(1 << row for row in kept)
    new_keep = (1 << len(kept)) - 1

    def project(column):
        return sum(1 << position for position, row in enumerate(kept)
                   if column & (1 << row))

    def match(index, remaining):
        if index == len(old):
            return True
        source = old[index]
        for target in sorted(set(remaining)):
            counts["column_checks"] += 1
            if project(source) != target & new_keep:
                continue
            retiring, starting = source & ~old_keep, target & ~new_keep
            if retiring and starting:
                if mark is None:
                    raise AssertionError("A mixed column needs a marked row")
                is_old, row = mark
                if (retiring if is_old else starting) & (1 << row):
                    continue
                if (starting if is_old else retiring).bit_count() != 1:
                    continue
            rest = list(remaining)
            rest.remove(target)
            if match(index + 1, rest):
                return True
        return False

    return [new for new in candidates if match(0, list(new))]


def check(labels):
    counts = dict(column_checks=0, transitions=0, tables=0)
    configs = configurations(labels)
    moves = {}
    for width, sources in enumerate(configs):
        moves[width] = []
        for kept_count in range(width + 1):
            for kept in combinations(range(width), kept_count):
                for new_width in range(kept_count, WIDTH + 1):
                    marks = ([(True, row) for row in range(width) if row not in kept]
                             + [(False, row) for row in range(kept_count, new_width)])
                    for mark in marks or [None]:
                        table = []
                        for source in sources:
                            targets = successors(source, configs[new_width], kept,
                                                 mark, counts)
                            target_set = set(targets)
                            table.append(sum(1 << i for i, target in
                                             enumerate(configs[new_width])
                                             if target in target_set))
                            counts["tables"] += 1
                        moves[width].append((new_width, kept, mark, table))

    initial = (0, 1)
    queue = deque([initial])
    previous = {initial: None}
    while queue:
        state = queue.popleft()
        width, possible = state
        for new_width, kept, mark, table in moves[width]:
            counts["transitions"] += 1
            result = 0
            for index, image in enumerate(table):
                if possible & (1 << index):
                    result |= image
            move = (new_width, kept, mark)
            if not result:
                trace = [move]
                while previous[state] is not None:
                    state, move = previous[state]
                    trace.append(move)
                return list(map(len, configs)), len(previous), counts, trace[::-1]
            target = (new_width, result)
            if target not in previous:
                previous[target] = (state, move)
                queue.append(target)
    return list(map(len, configs)), len(previous), counts, None


if __name__ == "__main__":
    for labels in (5, 4):
        print(labels, check(labels))

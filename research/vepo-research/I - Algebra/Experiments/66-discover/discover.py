"""Discover low-storage binary independent programs from counted DAGs."""

from collections import Counter
from dataclasses import dataclass

from trace_verify import _dot, _Index, _check_vector, _valid


@dataclass(frozen=True)
class Program:
    """Each item is a tuple with either one or two possible words."""

    stages: tuple

    def storage(self):
        return sum(len(word) for menu in self.stages for word in menu)


def _inspect(graph, start, final, work, max_scans):
    n = len(graph)
    live = [i in final for i in range(n)]
    for i in reversed(range(n)):
        for _, j, _ in graph[i]:
            if live[j]:
                live[i] = True

    remaining = 2 * n
    scans = 0
    stop = object()

    def stem(frontier, collected):
        nonlocal remaining, scans
        while True:
            options = {}
            for i in frontier:
                scans += 1 + len(graph[i])
                work['scans'] += 1 + len(graph[i])
                if scans > max_scans:
                    raise OverflowError('frontier scan limit exceeded')
                if i in final:
                    options[stop] = None
                for x, j, _ in graph[i]:
                    if live[j]:
                        options.setdefault(x, set()).add(j)
            if len(options) != 1 or stop in options:
                remaining -= len(collected)
                if remaining < 0 or not options or len(options) > 2:
                    return None
                return tuple(collected), ({} if len(options) == 1 else options)
            x, frontier = next(iter(options.items()))
            collected.append(x)
            if len(collected) > remaining:
                return None

    first = stem([i for i in start if live[i]], [])
    if first is None:
        return None
    head, branch = first
    choices = []
    while branch:
        parts = []
        next_branches = []
        for x, frontier in branch.items():
            ans = ((), {}) if x is stop else stem(frontier, [x])
            if ans is None:
                return None
            word, successors = ans
            parts.append(word)
            next_branches.append(successors)
        if bool(next_branches[0]) != bool(next_branches[1]):
            return None
        choices.append(tuple(parts))
        branch = next_branches[0]
    return head, choices


def _compact(head, choices):
    stages = [(head,)] if head else []
    for i, (a, b) in enumerate(choices):
        keep = int(i + 1 < len(choices))
        moved = 0
        while moved + keep < min(len(a), len(b)) and a[-1 - moved] == b[-1 - moved]:
            moved += 1
        if moved:
            stages.extend(((a[:-moved], b[:-moved]), (a[-moved:],)))
        else:
            stages.append((a, b))
    return Program(tuple(stages))


def _append(graph, head, choices):
    # Build the normalized candidate. Only its last binary choice may stop.
    root = len(graph)
    graph.append([])
    current = root
    for x in head:
        graph[current].append((x, len(graph), 1))
        current = len(graph)
        graph.append([])
    final = {}
    for menu in choices:
        ends = []
        for option in menu:
            if not option:
                final[current] = -1
                continue
            node = current
            for x in option[:-1]:
                graph[node].append((x, len(graph), 1))
                node = len(graph)
                graph.append([])
            ends.append((node, option[-1]))
        current = len(graph)
        graph.append([])
        for node, x in ends:
            graph[node].append((x, current, 1))
    final[current] = -1
    return root, final


def discover(graph, start, final, *, max_pairs=1_000_000,
             max_steps=5_000_000, max_scans=5_000_000, work=None):
    """Find a minimum-token program for the exact path counts or return None.

    All binary stages before the last binary stage must be prefix-free.
    Singleton stages can occur anywhere. Each graph edge emits one token
    and has a strictly larger destination index and positive integer weight.
    A limit error is inconclusive.
    """
    if not all(map(_valid, (max_pairs, max_steps, max_scans))):
        raise ValueError('expected positive integer limits')
    if work is None:
        work = Counter()
    graph = [list(edges) for edges in graph]
    start, final = dict(start), dict(final)
    _check_vector(start, len(graph))
    _check_vector(final, len(graph))
    for i, row in enumerate(graph):
        if any(type(j) is not int or not i < j < len(graph) or not _valid(w)
               for _, j, w in row):
            raise ValueError('expected forward edges with positive integer weights')
    ans = _inspect(graph, start, final, work, max_scans)
    if ans is None:
        return None
    head, choices = ans
    root, negative = _append(graph, head, choices)
    start[root] = 1
    final.update(negative)
    index = _Index(graph, start, work, max_pairs, max_steps)
    if _dot(final, index.project(final)):
        return None
    return _compact(head, choices)

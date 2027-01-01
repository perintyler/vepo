"""Factor finite trace menus for universal subsequence queries.

This research model takes immutable traces of hashable tokens. The returned
independent choices need not be possible original runs. A trace contains
a requirement if its tokens occur in order, with gaps allowed.
"""

from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass


def _automaton(words, work, max_states, max_edges):
    """Build reachable greedy cursors and minimize the partial acyclic DFA."""
    positions = []
    for word in words:
        index = {}
        for j, token in enumerate(word):
            index.setdefault(token, []).append(j)
        positions.append(index)
    letters = [t for t in positions[0] if all(t in row for row in positions)]
    queue = [(0,) * len(words)]
    known = set(queue)
    graph = {}
    edges = 0
    for state in queue:
        row = {}
        for token in letters:
            target = []
            for i, index in zip(state, positions):
                hits = index[token]
                j = bisect_left(hits, i)
                work['searches'] += 1
                if j == len(hits):
                    break
                target.append(hits[j] + 1)
            else:
                if edges >= max_edges:
                    raise OverflowError('transition limit exceeded')
                edges += 1
                child = tuple(target)
                row[token] = child
                if child not in known:
                    if len(queue) >= max_states:
                        raise OverflowError('state limit exceeded')
                    known.add(child)
                    queue.append(child)
        graph[state] = row

    # Every edge increases all coordinates. All reachable states accept.
    states = []
    height = []
    classes = {}
    intern = {}
    for state in sorted(queue, key=sum, reverse=True):
        row = {x: classes[t] for x, t in graph[state].items()}
        key = frozenset(row.items())
        if key not in intern:
            intern[key] = len(states)
            states.append(row)
            height.append(1 + max((height[t] for t in row.values()), default=-1))
        classes[state] = intern[key]
    work.update(raw=len(queue), raw_edges=edges, min_states=len(states),
                min_edges=sum(map(len, states)))
    return states, height, classes[queue[0]], classes


def _cuts(states, height, root, work):
    """Mark obstructed suffix heights by range additions."""
    top = height[root]
    spine = [root]
    while height[spine[-1]]:
        spine.append(max(states[spine[-1]].values(), key=height.__getitem__))

    # Residuals on a longest path are nested by subsequence closure. For
    # each symbol a given target therefore occurs in one interval of heights.
    intervals = {}
    onset = {}
    for h, state in enumerate(reversed(spine)):
        for token, target in states[state].items():
            onset.setdefault(token, h)
            runs = intervals.setdefault(token, {})
            runs.setdefault(target, [h, h])[1] = h

    delta = [0] * (top + 2)

    def forbid(a, b):
        if a <= b:
            delta[a] += 1
            delta[b + 1] -= 1

    for state, row in enumerate(states):
        h = height[state]
        # Missing transitions all have the same dead target. Only the
        # earliest onset of a missing symbol is needed to cover their union.
        for token, start in onset.items():
            work['missing_probes'] += 1
            if token not in row:
                forbid(start, h)
                break
        for token, target in row.items():
            low = height[target] + 1
            run = intervals[token].get(target)
            if run is None:
                forbid(low, h)
            else:
                i, j = run
                forbid(low, min(h, i - 1))
                forbid(max(low, j + 1), h)

    ranks = []
    active = 0
    for h in range(top + 1):
        active += delta[h]
        if not active:
            ranks.append(h)
    return tuple(reversed(ranks))


def _advance(word, demand, i):
    for token in word:
        if i == len(demand):
            break
        if token == demand[i]:
            i += 1
    return i


@dataclass(frozen=True)
class TracePlan:
    stages: tuple
    heights: tuple

    def avoids(self, requirement):
        """Return one compiled trace violating the requirement, or None."""
        demand = tuple(requirement)
        path = []
        i = 0
        for group in self.stages:
            if i == len(demand):
                return None
            # Less progress can never help a later independent stage.
            j, index = min((_advance(word, demand, i), k)
                           for k, word in enumerate(group))
            path.append(group[index])
            i = j
        if i == len(demand):
            return None
        return tuple(token for word in path for token in word)


def compile_traces(traces, *, max_states=100_000, max_edges=1_000_000, work=None):
    """Return the finest stages preserving universal ordered token demands.

    Bounds apply to raw reachable cursor states and transitions per call.
    Exceeding either raises OverflowError. An optional Counter records work.
    There is no retained identity or availability information.
    """
    if type(max_states) is not int or max_states < 1:
        raise ValueError('max_states must be a positive integer')
    if type(max_edges) is not int or max_edges < 0:
        raise ValueError('max_edges must be a nonnegative integer')
    if work is None:
        work = Counter()
    words = list(dict.fromkeys(map(tuple, traces)))
    if not words:
        raise ValueError('expected at least one trace')
    states, height, root, classes = _automaton(words, work, max_states, max_edges)
    ranks = _cuts(states, height, root, work)

    # A cut at h accepts all demands ending at height at least h.
    # Its latest greedy finish can be attained separately on each trace.
    largest = [[0] * len(words) for _ in range(height[root] + 1)]
    for position, state in classes.items():
        group = largest[height[state]]
        for j, v in enumerate(position):
            group[j] = max(group[j], v)
    for h in reversed(range(height[root])):
        for j, v in enumerate(largest[h + 1]):
            largest[h][j] = max(largest[h][j], v)

    stages = []
    for a, b in zip(ranks, ranks[1:]):
        pieces = dict.fromkeys(w[l:r] for w, l, r in zip(words, largest[a], largest[b]))
        minimal = []
        for word in sorted(pieces, key=len):
            # A longer alternative containing a retained one adds no test.
            if not any(_advance(word, v, 0) == len(v) for v in minimal):
                minimal.append(word)
        stages.append(tuple(minimal))
    return TracePlan(tuple(stages), ranks)

"""Reachability and safe publication for single-target modules. See ROUTING.md."""

from collections import deque
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter


def _index(value, size):
    return type(value) is int and 0 <= value < size


@dataclass(frozen=True)
class Batch:
    """One safe serial order and whether every subset is safe."""

    order: tuple[int, ...]
    independent: bool


@dataclass(frozen=True)
class Routing:
    """targets[i][s] is the module used by state s of module i, or None."""

    targets: tuple[tuple[int | None, ...], ...]
    edges: tuple[tuple[tuple[int, int], ...], ...]

    def __post_init__(self):
        if (type(self.targets) is not tuple or not self.targets
                or type(self.edges) is not tuple or len(self.edges) != len(self.targets)):
            raise ValueError("expected matching nonempty tuples")
        for i, (row, links) in enumerate(zip(self.targets, self.edges)):
            if type(row) is not tuple or not row or type(links) is not tuple:
                raise ValueError("expected nonempty states and a tuple of links")
            for j in row:
                if j is not None and (not _index(j, len(self.targets)) or j == i):
                    raise ValueError("invalid target")
            for link in links:
                if (type(link) is not tuple or len(link) != 2
                        or not all(_index(s, len(row)) for s in link) or link[0] == link[1]):
                    raise ValueError("invalid local transition")

    def _selection(self, states):
        if (type(states) is not tuple or len(states) != len(self.targets)
                or not all(_index(s, len(row)) for s, row in zip(states, self.targets))):
            raise ValueError("invalid state indices")
        return tuple(row[s] for row, s in zip(self.targets, states))

    @staticmethod
    def _order(*selections):
        graph = TopologicalSorter()
        for i, options in enumerate(zip(*selections)):
            graph.add(i, *(j for j in options if j is not None))
        return tuple(graph.static_order())

    def component(self, start):
        """Return all reachable local states. Joint selections must still be acyclic."""
        self._order(self._selection(start))
        allowed = tuple(frozenset(range(len(row))) for row in self.targets)
        neighbors = []
        for row, links in zip(self.targets, self.edges):
            adjacent = [set() for _ in row]
            for a, b in links:
                adjacent[a].add(b)
                adjacent[b].add(a)
            neighbors.append(adjacent)

        while True:
            reverse = {i: set() for i in range(len(start))}
            reverse[None] = set()
            for i, states in enumerate(allowed):
                for s in states:
                    reverse[self.targets[i][s]].add(i)

            updated = []
            for i, initial in enumerate(start):
                # A target must have a possible route avoiding this module.
                safe = {None}
                queue = deque([None])
                while queue:
                    for j in reverse[queue.popleft()] - safe:
                        if j != i:
                            safe.add(j)
                            queue.append(j)

                seen = {initial}
                queue.append(initial)
                while queue:
                    for s in neighbors[i][queue.popleft()] - seen:
                        if s in allowed[i] and self.targets[i][s] in safe:
                            seen.add(s)
                            queue.append(s)
                updated.append(frozenset(seen))
            if tuple(updated) == allowed:
                return allowed
            allowed = tuple(updated)

    def reachable(self, start, goal):
        """Decide existence of a migration. Both endpoints must be valid."""
        self._order(self._selection(goal))
        return all(s in options for s, options in zip(goal, self.component(start)))

    def batch(self, start, goal):
        """Require one local edge per changed module and valid endpoints."""
        old = self._selection(start)
        new = self._selection(goal)
        self._order(old)
        order = tuple(i for i in self._order(new) if start[i] != goal[i])
        for i in order:
            a, b = start[i], goal[i]
            if (a, b) not in self.edges[i] and (b, a) not in self.edges[i]:
                raise ValueError("change requires more than one local step or is unreachable")
        try:
            self._order(old, new)
        except CycleError:
            return Batch(order, False)
        return Batch(order, True)

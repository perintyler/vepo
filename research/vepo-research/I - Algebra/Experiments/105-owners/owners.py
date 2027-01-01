"""Minimum-owner simultaneous repair plans on public test graphs."""

from bisect import bisect_right
from collections import Counter
from itertools import combinations

from directed import Directed


def _groups(entries):
    groups = {}
    for start, i, owner in entries:
        groups.setdefault(owner, []).append((start, i))
    return groups


def _take(free, row, due):
    """Pack a sorted owner row into the earliest compatible open slots."""
    j = 0
    scan = free
    while scan and j < len(row):
        bit = scan & -scan
        scan ^= bit
        if row[j][0] <= due[bit.bit_length()-1]:
            free ^= bit
            j += 1
    return free


def _slots(groups, due, work):
    best = {(1 << len(due))-1: ()}
    for owner, row in groups.items():
        for free, chosen in list(best.items()):
            work['transitions'] += 1
            new = _take(free, row, due)
            if new not in best or len(best[new]) > len(chosen)+1:
                best[new] = chosen + (owner,)
    return best[0]


def _enough(entries, owners, due):
    q = 0
    for start, i, owner in entries:
        if start > due[q]:
            return False
        if owner in owners:
            q += 1
            if q == len(due):
                return True
    return False


def _subsets(groups, entries, due, work):
    for k in range(1, min(len(groups), len(due))+1):
        for group in combinations(groups, k):
            work['subsets'] += 1
            if _enough(entries, set(group), due):
                return group
    raise ValueError('infeasible')


def matching_counts(entries, due):
    """Counts of deadline bijections by number of owners, polynomial space.

    Entries are sorted triples (exposure, index, owner), one per test.
    Deadlines are nondecreasing and labeled even when tied.
    """
    groups = _groups(entries)
    rows = [[a for a, _ in row] for row in groups.values()]
    k = len(due)
    answer = [0]*(k+1)
    for mask in range(1 << k):
        sub = [d for j, d in enumerate(due) if mask >> j & 1]
        poly = Counter({(0, 0): 1})
        for row in rows:
            ways = [1]+[0]*len(sub)
            for j, d in enumerate(sub):
                n = bisect_right(row, d)
                for q in range(min(j+1, n), 0, -1):
                    ways[q] += ways[q-1] * (n-q+1)
            prev = list(poly.items())
            for (q, h), v in prev:
                for j in range(1, min(k-q, len(sub))+1):
                    if ways[j]:
                        poly[q+j, h+1] += ways[j]*v
        sign = (-1)**(k-len(sub))
        for h in range(k+1):
            answer[h] += sign*poly[k, h]
    return answer


class Owners(Directed):
    """Public metadata. Every replica applies the same calls and replies."""

    def __init__(self, ranks, footprints, owners, status=None, *, work=None):
        super().__init__(ranks, footprints, status, work=work)
        self.owners = tuple(owners)
        if len(self.owners) != self.n or any(type(v) is not int for v in self.owners):
            raise ValueError('one integer owner per test required')

    def announce(self, invalidated):
        """Accumulate declared changes without intervening observations."""
        e = self._edge(invalidated)
        if e and e not in self._edges:
            raise ValueError('undeclared footprint')
        for i in e:
            self._set(i, None)

    def problem(self):
        entries = sorted((self._incoming[i].top(), i, self.owners[i])
                         for i, v in enumerate(self._status) if v is None
                         and self._incoming[i].top() < self._end)
        due = []
        debt = 0
        tree = self._difference
        for j in range(self._end):
            debt += tree.data[tree.base+j][0]
            if debt > len(due):
                due.extend([j]*(debt-len(due)))
        return entries, due

    def plan(self, method='auto'):
        if method not in ('auto', 'slots', 'subsets', 'earliest'):
            raise ValueError('invalid method')
        k = self.needed()
        if not k:
            return ()
        entries, due = self.problem()
        groups = _groups(entries)
        if method == 'earliest' or (method == 'auto' and (k == 1 or len(entries) == k)):
            return tuple(i for _, i, _ in entries[:k])
        if method == 'auto' and k == 2:
            for row in groups.values():
                if len(row) >= 2 and row[0][0] <= due[0] and row[1][0] <= due[1]:
                    return row[0][1], row[1][1]
            return tuple(i for _, i, _ in entries[:2])
        if method == 'slots' or (method == 'auto' and k < len(groups)):
            chosen = _slots(groups, due, self.work)
        else:
            chosen = _subsets(groups, entries, due, self.work)
        keep = set(chosen)
        return tuple(i for _, i, owner in entries if owner in keep)[:k]

    def parallel(self, inspect, method='auto'):
        """One logical wave. inspect receives the complete tuple of indices."""
        indices = self.plan(method)
        if indices:
            values = list(inspect(indices))
            if len(values) != len(indices) or any(type(v) is not bool for v in values):
                raise ValueError('expected one boolean per selected test')
            self.work['waves'] += 1
            self.work['contacts'] += len({self.owners[i] for i in indices})
            self.work['queries'] += len(indices)
            for i, value in zip(indices, values):
                self._set(i, value)
        assert not self.needed()
        return self.repair(None)

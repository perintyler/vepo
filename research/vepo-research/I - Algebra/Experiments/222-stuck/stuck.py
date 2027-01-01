"""Choose a notice grouping by separating incompatible mergers at a stalled peel."""
from functools import lru_cache
from itertools import combinations
from typing import NamedTuple

from channels import Channels
from grouping import possible
from progress import _bits
from residuals import upsets


class Result(NamedTuple):
    price: int
    order: tuple
    graph_bound: int
    splits: int
    work: int


def solve(down, teams, trace, limit=200000):
    base = Channels(down, teams, trace)
    votes = []
    edges = set()
    for tests in base.tests.values():
        start = len(votes)
        votes.extend(dict.fromkeys((t.direct, t.need) for t in tests))
        for i, j in combinations(range(start, len(votes)), 2):
            if possible(down, [votes[i], votes[j]]):
                edges.add((i, j))
    up = upsets(down)
    work = splits = 0

    def charge():
        nonlocal work
        work += 1
        if work > limit:
            raise OverflowError("coloring and split budget")

    def cliques(adj, group, candidates, excluded):
        charge()
        if not candidates | excluded:
            yield group
            return
        pivot = next(_bits(candidates | excluded))
        for i in _bits(candidates & ~adj[pivot]):
            bit = 1 << i
            yield from cliques(adj, group | bit, candidates & adj[i], excluded & adj[i])
            candidates ^= bit
            excluded |= bit

    @lru_cache(None)
    def partition(active, pairs):
        charge()
        if not pairs:
            return tuple(1 << i for i in _bits(active))
        adj = {}
        for i, j in pairs:
            adj[i] = adj.get(i, 0) | (1 << j)
            adj[j] = adj.get(j, 0) | (1 << i)
        p = min(adj, key=lambda i: (adj[i].bit_count(), i))
        component = frontier = 1 << p
        while frontier:
            more = 0
            for i in _bits(frontier):
                more |= adj[i]
            frontier = more & ~component
            component |= frontier
        if component != active:
            inside = frozenset(e for e in pairs if component >> e[0] & 1)
            return partition(component, inside) + partition(active ^ component, pairs-inside)
        best = None
        for g in cliques(adj, 1 << p, adj[p], 0):
            left = frozenset((i, j) for i, j in pairs if not (g >> i | g >> j) & 1)
            parts = (g,)+partition(active ^ g, left)
            if best is None or len(parts) < len(best):
                best = parts
        return best

    def attempt(groups):
        blockers = [[] for _ in down]
        for group in groups:
            for i in _bits(group):
                c = votes[i][0]
                for j in _bits(group):
                    d = votes[j][1]
                    for x in _bits(c & ~d):
                        blockers[x].append(d)
        left = (1 << len(down))-1
        seq = []
        while left:
            old = left
            for i in range(len(down)-1, -1, -1):
                bit = 1 << i
                if up[i] & left == bit and all(d & ~left for d in blockers[i]):
                    seq.append(i)
                    left ^= bit
            if old == left:
                break
        return tuple(reversed(seq)), left

    all_votes = (1 << len(votes))-1

    @lru_cache(None)
    def visit(pairs):
        nonlocal splits
        charge()
        groups = partition(all_votes, pairs)
        seq, left = attempt(groups)
        if not left:
            return len(groups), seq
        splits += 1
        branches = set()
        for x in _bits(left):
            bit = 1 << x
            if up[x] & left != bit:
                continue
            banned = frozenset((i, j) for i, j in pairs if any(
                votes[a][0] & bit and not votes[b][1] & (~left | bit)
                for a, b in ((i, j), (j, i))))
            assert banned
            branches.add(banned)
        best = None
        tried = []
        for banned in sorted(branches, key=lambda s: (len(s), sorted(s))):
            if any(t <= banned for t in tried):
                continue
            tried.append(banned)
            ans = visit(pairs-banned)
            if best is None or ans < best:
                best = ans
            if best[0] == len(groups):
                break
        return best

    edges = frozenset(edges)
    price, order = visit(edges)
    return Result(price, order, len(partition(all_votes, edges)), splits, work)

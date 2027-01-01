"""Navigate legal file mixtures and update a fixed syntax cache through edits."""

import argparse
import json
from pathlib import Path
from typing import NamedTuple

from atomic_groups import union
from future_queries import compile_sources
from ideal_index import Ideals, largest_residual
from line_edits import read_snapshot
from products import bits


class Cache(NamedTuple):
    read: int
    values: int
    tag: int


class Navigator:
    def __init__(self, queries):
        self.q = queries
        self.a = queries.a
        self.index = Ideals(self.a, queries.work)
        self.shared = sum(b for b in self.a.pred if queries.visible[b] != queries.always[b])

    def essential(self, batch):
        return sum(b for b, roots in self.q.visible.items() if roots & batch)

    def edit(self, x, action):
        if not 1 <= abs(action) <= len(self.a.ids):
            raise ValueError("expected signed one-based group number")
        b = 1 << (abs(action)-1)
        return x | self.index.down(b) if action > 0 else x & ~self.index.up(b)

    def summary(self):
        q = self.q
        sizes = self.index.size
        essential = self.essential(q.catalog)
        upper, _ = largest_residual(self.index, q.visible, q.always, q.catalog)
        endpoints = []
        for new in (False, True):
            fixed = q.fixed_at_endpoint(new)
            value, batch = largest_residual(self.index, q.visible, fixed, q.catalog)
            session = Session(self, batch)
            state = self.a.universe if new else 0
            if session.alphabet(session.capture(state)) != value:
                raise ValueError("endpoint bound failed replay")
            endpoints.append(value)
        if not max(endpoints) <= upper <= sizes(self.shared):
            raise ValueError("inconsistent tag bounds")
        return dict(roots=len(q.roots), groups=len(self.a.ids),
                    legal=sizes(self.a.universe), future=sizes(essential),
                    conditional_groups=self.shared.bit_count(),
                    shared_values=sizes(self.shared), endpoint_maxima=endpoints,
                    worst_range=[max(endpoints), upper])

    def catalog(self):
        return dict(names=list(self.q.roots), groups=[
            dict(number=i, files=[self.a.paths[b.bit_length()-1] for b in bits(unit)],
                 requires=[b.bit_length() for b in bits(self.a.pred[1 << (i-1)])])
            for i, unit in enumerate(self.a.units, 1)])


class Session:
    """A fixed batch and tag policy. Never retain the underlying source state."""

    def __init__(self, navigator, batch, shared=False):
        if batch < 0 or batch & ~navigator.q.catalog:
            raise ValueError("invalid workload")
        self.nav, self.batch, self.shared = navigator, batch, shared
        self.essential = navigator.essential(batch)

    def scope(self, read, values):
        if self.shared:
            return self.nav.shared
        index = self.nav.index
        fixed = index.down(values) | index.up(read ^ values)
        return self.essential & ~fixed

    def alphabet(self, cache):
        return self.nav.index.size(self.scope(cache.read, cache.values))

    def capture(self, x):
        index = self.nav.index
        if not 0 <= x <= self.nav.a.universe or index.down(x) != x:
            raise ValueError("expected a legal ideal")
        read, values = self.nav.q.observe(x, self.batch)
        scope = self.scope(read, values)
        return Cache(read, values, index.rank(scope, x & scope))

    def extend(self, cache):
        read, values, tag = cache
        if not 0 <= read <= self.nav.a.universe or values < 0 or values & ~read:
            raise ValueError("invalid cached observation")
        scope = self.scope(read, values)
        candidate = self.nav.index.down(values | self.nav.index.select(scope, tag))
        if self.capture(candidate) != cache:
            raise ValueError("inconsistent cached observation")
        return candidate

    def advance(self, cache, action):
        return self.capture(self.nav.edit(self.extend(cache), action))

    def describe(self, cache):
        values = self.alphabet(cache)
        return dict(read=cache.read, values=cache.values, tag=cache.tag,
                    tag_values=values, tag_bits=(values-1).bit_length())


def navigate(nav, rank, names, actions, shared):
    ids = nav.q.roots
    if names is None:
        batch = nav.q.catalog
    else:
        if not set(names) <= ids.keys() or len(set(names)) != len(names):
            raise ValueError("unknown or repeated spelling")
        batch = union(ids[name] for name in names)
    session = Session(nav, batch, shared)
    initial = nav.index.select(nav.a.universe, rank)
    cache = session.capture(initial)
    path = [session.describe(cache)]
    for action in actions:
        cache = session.advance(cache, action)
        path.append(dict(action=action, **session.describe(cache)))
    return dict(shared=shared, source_rank=rank, workload_size=batch.bit_count(),
                future=nav.index.size(session.essential), path=path)


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = json.loads(Path(__file__).with_name("order_pairs.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--pair", choices=pairs)
    selection.add_argument("--all", action="store_true")
    parser.add_argument("--catalog", action="store_true")
    parser.add_argument("--rank", type=int, default=0)
    parser.add_argument("--names", nargs="*", help="omit to use all roots, pass alone for empty")
    parser.add_argument("--actions", type=int, nargs="+", help="positive import, negative reset")
    parser.add_argument("--shared", action="store_true", help="use the workload-independent tag")
    args = parser.parse_args(argv)
    results = {}
    for label in pairs if args.all else [args.pair]:
        refs = pairs[label]
        q, stats = compile_sources(*map(read_snapshot, refs))
        nav = Navigator(q)
        result = dict(refs=refs, parser=stats, work=q.work)
        if args.catalog:
            result.update(nav.catalog())
        else:
            result.update(nav.summary())
            result["run"] = navigate(nav, args.rank, args.names, args.actions or [], args.shared)
        results[label] = result
    print(json.dumps(results, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

"""Construct logical atomic batches through or between indexed source maps."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

from line_edits import read_snapshot
from migration_check import require
from source_ordinal import Atlas, quotient
from order_blocks import Work
from visit_route import REFS


CONTROL = 1425
HINTS = Path(__file__).with_name("waypoint_times.json")


def verify_times(encoded, labels, clauses, mode):
    """Check every scheduling inequality before restricting to any target."""
    limit = 23 if mode == "dual" else 24
    require(mode in ("off", "on", "dual"))
    require(type(encoded) is str and len(encoded) == len(labels))
    times = {v: ord(c)-97 for v, c in zip(sorted(labels), encoded)}
    require(all(0 <= t < limit for t in times.values()))
    batches = [set() for _ in range(limit)]
    for v, t in times.items():
        batches[t].add(v)
    for batch in batches:
        require(len(set().union(*(labels[v] for v in batch))) <= 8)
    for row in clauses:
        left = {-i for i in row if i < 0}
        right = {i for i in row if i > 0}
        require(left and right)
        if mode == "dual":
            left, right = right, left
        elif mode == "off":
            if CONTROL in left:
                continue
            right.discard(CONTROL)
            if not right:
                continue
        elif CONTROL in right:
            right = {CONTROL}
        require(max(times[i] for i in left) >= max(times[i] for i in right))
    return tuple(map(frozenset, batches))


class Routes:
    def __init__(self, atlas, hints=None):
        if hints is None:
            hints = json.loads(HINTS.read_bytes())
        require(hints["mapping"] == atlas.mapping)
        self.atlas = atlas
        rep, clauses = quotient(atlas.ids, atlas.clauses, Work())
        require(rep == atlas.rep and rep[CONTROL] == CONTROL)
        self.variables = set(rep.values())
        self.labels = defaultdict(set)
        for j, stream in enumerate(atlas.streams):
            for g, _ in stream:
                if g:
                    self.labels[rep[abs(g)]].add(j)
        require(self.labels.keys() == self.variables)
        self.orders = {mode: verify_times(hints[mode], self.labels, clauses, mode)
                       for mode in ("off", "on", "dual")}
        require(max(map(len, self.labels.values())) == 8)
        mask = int(hints["adversary"], 16)
        self.adversary = {i for i in self.variables if (mask >> i) & 1}
        require(sum(1 << i for i in self.adversary) == mask)
        atlas.validate(self.expand(self.adversary))
        self.demand = [len(self.files(side)) for side in
                       (self.adversary, self.variables - self.adversary)]
        require(sum((n + 7)//8 for n in self.demand) == 38)

    def expand(self, selected):
        return {i: v in selected for i, v in self.atlas.rep.items()}

    def files(self, batch):
        return set().union(*(self.labels[v] for v in batch))

    def target(self, rank):
        m = self.atlas.select(rank)
        return {v for v in self.variables if m[v]}

    def up(self, selected):
        """From an admissible selection to all on, by reversing the dual order."""
        return [batch - selected for batch in reversed(self.orders["dual"]) if batch - selected]

    def waypoint(self, selected):
        require(selected <= self.variables)
        self.atlas.validate(self.expand(selected))
        order = self.orders["on" if CONTROL in selected else "off"]
        prefix = [batch & selected for batch in order if batch & selected]
        return prefix + self.up(selected), len(prefix)

    def between(self, start, end):
        for selected in (start, end):
            require(selected <= self.variables)
            self.atlas.validate(self.expand(selected))
        if start == end:
            return []
        return self.up(start) + self.up(end)[::-1]

    def patches(self, start, moves):
        """Yield destination representatives and a path-to-bytes patch. None deletes."""
        require(start <= self.variables)
        self.atlas.validate(self.expand(start))
        current = frozenset(start)
        for move in moves:
            require(move and move <= self.variables)
            files = self.files(move)
            require(len(files) <= 8)
            current = current ^ move
            model = self.expand(current)
            self.atlas.validate(model)
            patch = {}
            for j in sorted(files):
                buf = b"".join(b for g, b in self.atlas.streams[j]
                               if not g or model[abs(g)] == (g > 0))
                patch[self.atlas.paths[j]] = buf or None
            yield current, patch


def replay(routes, start, moves, end, checkpoint=None):
    """Cross-check incremental assignments against full reconstruction at each stop."""
    atlas = routes.atlas
    files = atlas.materialize(routes.expand(start))
    current = start
    visits = peak = written = scanned = 0
    if checkpoint is not None and checkpoint[0] == 0:
        require(checkpoint[1] == start)
    for j, (current, patch) in enumerate(routes.patches(start, moves), 1):
        visits += len(patch)
        peak = max(peak, len(patch))
        for path, buf in patch.items():
            require(files.get(path) != buf)
            if buf is None:
                del files[path]
            else:
                files[path] = buf
                written += len(buf)
        require(files == atlas.materialize(routes.expand(current)))
        scanned += sum(map(len, files.values()))
        require(scanned <= 500 * 1024**2)
        if checkpoint is not None and j == checkpoint[0]:
            require(current == checkpoint[1])
    require(checkpoint is None or 0 <= checkpoint[0] <= len(moves))
    require(current == end)
    return dict(batches=len(moves), peak=peak, writes=visits, payload=written)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--via", type=int)
    parser.add_argument("--pair", type=int, nargs=2, default=[0, 10**12])
    args = parser.parse_args()
    atlas = Atlas(*(read_snapshot(ref) for ref in REFS))
    routes = Routes(atlas)
    via = routes.adversary if args.via is None else routes.target(args.via)
    k = atlas.rank(routes.expand(via))
    require(routes.target(k) == via)
    moves, stop = routes.waypoint(via)
    stats = replay(routes, set(), moves, routes.variables, (stop, via))
    start, end = map(routes.target, args.pair)
    paired = replay(routes, start, routes.between(start, end), end)
    require(stats["batches"] <= 47 and paired["batches"] <= 46)
    print(json.dumps(dict(mapping=atlas.mapping, lower_witness=routes.demand, ordinal=k,
                          waypoint=stats, stop=stop, ranks=args.pair, pair=paired), sort_keys=True))


if __name__ == "__main__":
    main()

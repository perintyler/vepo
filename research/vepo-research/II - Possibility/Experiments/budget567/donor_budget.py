"""Search the screened Vepo family under every hard donor cap across one jump."""

import argparse
import json

from attached_inverse import lift, observe, satisfies
from attached_ordinal import fingerprint
from budget_frontier import certify, join, locate
from budget_window import Window
from byte_median import PATH
from donor_response import Problem, Response, labels
from migration_check import require
from order_blocks import Work
from resource_blocks import blocks
from source_ordinal import digest


class Budgets:
    """Index the least mean loss under a labelled distance cap to the newer donor."""

    def __init__(self, response):
        window = self.window = Window(response)
        self.blocks = Work()
        self.join = Work()
        end = window.high-window.low
        require((window.low, window.high, window.span) == (2093476, 2160073, 4188592))
        self.rows = join(blocks(window, self.blocks), window.price, window.cap, end, self.join)
        self.results = certify(self.rows, window.price, window.cap, end)
        self.mapping = digest(["budget-v1", response.mapping, self.results])

    def lookup(self, limit):
        """Return total loss, exact multiplicity and distance of a selected witness."""
        w = self.window
        require(type(limit) is int and w.low <= limit <= w.high)
        h, c, n, _, _ = self.rows[locate(self.rows, limit-w.low)]
        delta, remainder = divmod(c-w.price*h, w.scale)
        require(not remainder)
        return w.loss+delta, n, w.low+h

    def model(self, limit):
        """Check feasibility, distance and objective using the original terms."""
        loss, _, distance = self.lookup(limit)
        w = self.window
        p = w.response.problem
        mask = self.rows[locate(self.rows, limit-w.low)][3]
        x = {i: value ^ bool(mask >> i & 1) for i, value in w.x.items()}
        require(all(satisfies(c, x) for c in p.clauses))
        score = actual = 0
        for j, present in enumerate(labels(p.chunks, x)):
            _, _, _, _, b, v = p.chunks[j]
            actual += b * (present != w.response.target[j])
            score += b * (p.a.total-v if present else v)
        require(score == loss and actual == distance <= limit)
        return x

    def select(self, limit):
        """Reconstruct one minimizing map and its full legal item assignment."""
        a = self.window.response.problem.a
        x = self.model(limit)
        full = lift(a.atlas, {i: x[i] for i in a.source}, a.archive)
        return observe(a.atlas.paths, a.atlas.materialize(full), Work()), full


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=2094296)
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    p = Problem()
    response = Response(p, "new")
    index = Budgets(response)
    w = index.window
    samples = {}
    for limit in [w.low, w.span//2, (w.low+w.high)//2, w.high]:
        samples[limit] = fingerprint(index.select(limit)[0])
    require(samples[w.span//2] == "a7eb1b9cf8879c4b3f34d7bb4d9f8a2ea4d364f64860a6700c494aaa3694cd3e")
    loss, count, distance = index.lookup(args.limit)
    files, full = index.select(args.limit)
    rank = p.a.rank(files)
    require(p.a.select(rank) == (files, full))
    matched = p.screen.verify(files, index.model(args.limit), Work())
    checks = None
    if args.verify_formatter:
        from median_format import check
        checks = check(p.projections, PATH, files)
    print(json.dumps(dict(mapping=index.mapping, results=index.results, samples=samples,
                          limit=args.limit, total_loss=loss, mean=loss/p.a.total, optimal=count,
                          distance_new=distance, distance_old=w.span-distance,
                          image=fingerprint(files), attached_ordinal=rank, matched=matched,
                          formatter=checks, blocks=index.blocks, join=index.join,
                          reduction=w.work, open_labels=len(w.free), variables=len(w.variables),
                          inference=p.inference, discovery=p.discovery, response=response.work),
                     sort_keys=True))


if __name__ == "__main__":
    main()

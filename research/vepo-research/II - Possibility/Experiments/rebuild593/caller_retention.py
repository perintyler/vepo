"""Synthesize a minimum-loss attached map for a set of required caller chunks."""

import argparse
import json
from pathlib import Path

from attached_inverse import lift, observe, satisfies
from attached_ordinal import fingerprint
from byte_median import PATH
from call_inventory import discover, reparse
from donor_response import labels
from migration_check import require
from order_blocks import Work
from retention_proof import Certificate, cost
from screened_median import Problem
from source_ordinal import digest


INSTANCE = "31529a3336f181e21de3d5e05cb4e44aa625df39bb410845a9db756592666f95"


class Retention:
    def __init__(self, problem):
        self.problem = problem
        self.parsing = Work()
        self.proof = Work()
        self.newer = set()
        self.records, extra = discover(problem, self.parsing, self.newer)
        self.clauses = problem.clauses + extra
        data = Path(__file__).with_name("retention_proof.json").read_bytes()
        self.size = len(data)
        doc = json.loads(data)
        require(digest([problem.mapping, self.clauses, doc["requests"]]) == INSTANCE)
        a = problem.a
        self.index = Certificate(doc, a.source | a.gates.keys(), self.clauses,
                                 problem.chunks, a.total, self.proof)
        self.mapping = digest([INSTANCE, doc])

    def select(self, requests, work):
        active = frozenset(requests)
        p = self.problem
        a = p.a
        loss, model = self.index.model(active)
        live = labels(p.chunks, model)
        require(all(live[i] for i in active))
        require(all(satisfies(c, model) for c in self.clauses))
        require(loss == cost(p.chunks, a.total, model))
        full = lift(a.atlas, {j: model[j] for j in a.source}, a.archive)
        files = observe(a.atlas.paths, a.atlas.materialize(full), work)
        return loss, files, model, full


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--keep", type=int, nargs="+", help="zero-based caller chunk indices")
    selection.add_argument("--all", action="store_true")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    p = Problem()
    r = Retention(p)
    index = r.index
    chosen = index.requests if args.all else set(args.keep or [])
    if not chosen <= index.requests:
        parser.error("unknown caller indices " + str(sorted(chosen - index.requests)))
    work = Work()
    loss, image, x, full = r.select(chosen, work)
    position = p.a.rank(image)
    require(p.a.select(position) == (image, full))
    matched = p.screen.verify(image, x, work)
    records = reparse(image, r.records, p.chunks, x, work)
    formatter = None
    if args.verify_formatter:
        from median_format import check
        formatter = check(p.projections, PATH, image)
    print(json.dumps(dict(mapping=r.mapping, requests=sorted(index.requests),
                          selected=sorted(chosen), population=p.a.total, numerator=loss,
                          mean=loss/p.a.total, clauses=len(r.clauses), bytes=r.size,
                          decisions=sum(len(b)-1 for b in index.blocks),
                          switches=index.width, inference=p.inference, parsing=r.parsing,
                          screen=p.discovery, proof=r.proof, verification=work,
                          matched=matched, inventory=records, formatter=formatter,
                          attached_ordinal=position, image=fingerprint(image),
                          paths=len(image), size=sum(map(len, image.values()))), sort_keys=True))


if __name__ == "__main__":
    main()

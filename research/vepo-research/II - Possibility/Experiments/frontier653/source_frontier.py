"""Reconstruct the pinned source frontier and verify a sparse query certificate."""

import argparse
import json
from pathlib import Path

from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from repair_frontier import Frontier
from repair_rules import holds, labels, toggle, valid
from repair_sources import changed
from rust_observations import reader
from source_laws import Grounded
from source_ordinal import digest
from source_space import SourceSpace
from visit_route import REFS


def run(problem, inventory, fixture, model):
    variables = problem.a.source | problem.a.gates.keys()
    callers = {j: tuple(problem.chunks[j][2:4]) for j in sorted(inventory.older | inventory.newer)}
    rows = list(map(tuple, inventory.clauses))
    guards = problem.guards
    mapping = digest([problem.mapping, rows, guards, sorted(callers.items())])
    require(mapping == fixture["mapping"] == model["mapping"])
    chunks = [(p, (r, g), n) for p, _, r, g, n, _ in problem.chunks]
    engine = Frontier(rows, guards, callers, chunks)
    work = Work()

    def check(x):
        require(valid(x, rows))
        priced = engine.prices({i: x[i] for i in engine.support}, work)
        masks = engine.masks({i: x[i] for i in engine.mask_support}, work)
        require(0 < masks.count <= 2 and sum(v.count for v in priced.values()) == masks.count)
        answers = {}
        before = labels(x, callers)
        for cost, node in priced.items():
            for j in range(node.count):
                mask = node.select(j)
                y = toggle(x, mask)
                require(valid(y, rows+guards) and labels(y, callers) == before)
                delta = [(p, n) for p, r, n in chunks
                         if all(holds(x, t) for t in r) != all(holds(y, t) for t in r)]
                paths = {p for p, _ in delta}
                require(cost == (len(mask), len(paths), sum(n for _, n in delta)))
                require(mask not in answers)
                answers[mask] = cost, paths
        require(answers.keys() == {masks.select(j) for j in range(masks.count)})
        return answers

    # On this one old model each disjoint block forces another probe.
    anchor = int(fixture["anchor"], 16)
    base = {i: bool(anchor >> i & 1) for i in variables}
    old = check(base)
    blocks = {int(i): set(s) for i, s in fixture["blocks"].items()}
    require(blocks.keys() == engine.support)
    used = set()
    for i, block in blocks.items():
        require(block <= variables and block & engine.support == {i} and used.isdisjoint(block))
        used.update(block)
        new = check(toggle(base, block))
        require({s: c for s, (c, _) in old.items()} != {s: c for s, (c, _) in new.items()})
        require((old.keys() != new.keys()) == (i in engine.mask_support))

    active = model["active"]
    require(type(active) is list and all(type(i) is int for i in active))
    selected = set(active)
    require(selected <= variables and len(selected) == len(active))
    x = {i: i in selected for i in variables}
    answers = check(x)
    source, audit = problem.audit(inventory, x, not valid(x, guards))
    repairs = []
    for mask, (cost, paths) in sorted(answers.items(), key=lambda pair: pair[1][0]):
        y = toggle(x, mask)
        files, checks = problem.audit(inventory, y)
        affected = changed(source, files)
        repairs.append(dict(cost=cost, edit=sorted(mask), active=sorted(i for i in y if y[i]),
                            occurrence_paths=sorted(paths), changed_paths=affected, audit=checks))
    return dict(status="optimal", revisions=REFS, mapping=mapping, active=sorted(selected),
                source=audit, retained=sorted(labels(x, callers)), choices=repairs,
                variables=len(variables), clauses=len(rows), guards=len(guards), callers=len(callers),
                support=sorted(engine.support), mask_support=sorted(engine.mask_support),
                blocks=len(blocks), components=engine.components, compilation=engine.work,
                queries=work, discovery=problem.discovery, grounding=inventory.discovery)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="JSON with mapping and active from a prior source query")
    args = parser.parse_args()
    fixture = json.loads(Path(__file__).with_name("frontier_certificate.json").read_bytes())
    model = fixture
    if args.model:
        with open(args.model, "rb") as stream:
            data = stream.read(2**20+1)
        if len(data) > 2**20:
            parser.error("model exceeds one MiB")
        model = json.loads(data)
        if not isinstance(model, dict) or not {"mapping", "active"} <= model.keys():
            parser.error("expected a source model")
    try:
        old, new = map(read_snapshot, REFS)
        with reader() as binary:
            problem = SourceSpace(old, new, binary)
            result = run(problem, Grounded(problem, binary), fixture, model)
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

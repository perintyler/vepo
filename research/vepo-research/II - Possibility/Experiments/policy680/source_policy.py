"""Verify and navigate the exact inverse of a priced source repair frontier."""

import argparse
import json
from pathlib import Path

from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from policy_cube import VisibleCube
from policy_proof import Policy, frontier
from repair_rules import labels, toggle, valid
from rust_observations import reader
from source_laws import Grounded
from source_lift import audit_mask, decode, instance
from source_space import SourceSpace
from visit_route import REFS


def read(path):
    with path.open("rb") as stream:
        data = stream.read(2**20+1)
    if len(data) > 2**20:
        raise ValueError("input exceeds one MiB")
    return json.loads(data)


def run(problem, inventory, args):
    mapping, variables, base, hard, callers, chunks, _ = instance(problem, inventory)
    anchor = decode(read(Path(__file__).with_name("lift_example.json")), mapping, variables)
    proof = read(Path(__file__).with_name("lift_policy.json"))
    require(anchor is not None and mapping == proof["mapping"])
    policy = Policy(anchor, base, hard, callers, chunks, proof)
    cube = VisibleCube(policy, chunks)
    result = dict(mapping=mapping, revisions=REFS, guard_rows=len(policy.rows),
                  cube_size=cube.size, distinct_cube_outputs=cube.size*len(policy.answers),
                  choices=[dict(cost=c, flips=sorted(m)) for c, m in policy.answers],
                  proof_work=policy.work, discovery=problem.discovery, inventory=inventory.parsing,
                  grounding=inventory.discovery)
    if args.model is None:
        rank = args.cube_rank if args.cube_rank is not None else cube.size-1
        if not 0 <= rank < cube.size:
            return dict(result, status="invalid cube rank")
        x = cube.select(rank)
        require(policy.matches(x))
        result.update(cube_rank=rank)
    else:
        x = decode(read(args.model), mapping, variables)
        if x is None or not valid(x, base):
            return dict(result, status="invalid input")
    inside = policy.matches(x)
    result.update(inside=inside, before=sorted(i for i in x if x[i]),
                  retained=sorted(labels(x, callers)))
    if args.compare:
        work = Work()
        actual = frontier(x, hard, callers, chunks, work)
        require((set(actual) == set(policy.answers)) == inside)
        result.update(direct_work=work)
    if not inside:
        return dict(result, status="different frontier")
    if not 0 <= args.choice < len(policy.answers):
        return dict(result, status="invalid choice")
    cost, mask = policy.answers[args.choice]
    if args.model is None:
        visible = labels(toggle(x, mask), cube.observations)
        require(cube.inverse(visible) == (rank, args.choice))
    result.update(choice=args.choice, cost=cost)
    result.update(audit_mask(problem, inventory, x, hard, callers, chunks, mask, cost))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--model", type=Path, help="test a physical source_lift JSON model")
    select.add_argument("--cube-rank", type=int, help="zero-based input rank, default last")
    parser.add_argument("--choice", type=int, default=2, help="zero-based repair choice")
    parser.add_argument("--compare", action="store_true", help="also solve the selected input directly")
    args = parser.parse_args()
    try:
        old, new = map(read_snapshot, REFS)
        with reader() as binary:
            problem = SourceSpace(old, new, binary)
            result = run(problem, Grounded(problem, binary), args)
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

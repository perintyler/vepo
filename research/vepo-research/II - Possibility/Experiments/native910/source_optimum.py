"""Synthesize an optimal balanced attached Rust image and its batch schedule."""

import argparse
import json
from base64 import b64encode
from collections import defaultdict

from attached_ordinal import fingerprint
from line_edits import read_snapshot
from migration_check import require
from nearest_reduce import Infeasible
from repair_rules import labels
from route_winners import select_winner
from rust_observations import reader
from source_bridge import DEFAULTS
from source_laws import Grounded
from source_route import finish, prepare
from source_space import SourceSpace


def assemble(problem, active, work):
    """Reassemble by occurrence index independently of hidden selectors."""
    atlas = problem.a.atlas
    streams = dict(zip(atlas.paths, atlas.streams, strict=True))
    parts = defaultdict(list)
    for j in active:
        path, pos, _, _, n, _ = problem.chunks[j]
        data = streams[path][pos][1]
        require(len(data) == n)
        work.charge("assembled", n)
        parts[path].append(data)
    return {path: b"".join(seq) for path, seq in parts.items()}


def run(problem, inventory, objective="changed", rank=None, emit=False):
    route, chunks, images, callers, out = prepare(problem, inventory, "saturate")
    d = out["distance"]
    out.update(objective=objective, priority=["total flips", "peak batch", objective])
    middle = select_winner(route.start, route.end, route.rows, chunks, d//2, (d+1)//2,
                           rank, out, objective)
    result = finish(problem, inventory, route, images, callers, out, middle, True)
    if middle is None:
        return result
    obs = {j: q for j, (_, q, _) in enumerate(chunks)}
    active = result["active"]
    require(sorted(labels(middle, obs)) == active)
    older = labels(route.start, obs)
    delta = older ^ set(active)
    files = assemble(problem, active, out["work"])
    report = result["audit"]["middle"]
    require(fingerprint(files) == report["image"])
    prices = dict(size=sum(map(len, files.values())), occurrences=len(delta),
                  changed=sum(chunks[j][2] for j in delta))
    require(prices["size"] == report["size"] and prices[objective] == result["price"])
    result.update(prices=prices, older=sorted(older))
    if emit:
        out["work"].charge("live", 128)
        result["files_base64"] = {p: b64encode(buf).decode("ascii") for p, buf in files.items()}
        out["work"].charge("live", 128)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revisions", nargs=2, default=DEFAULTS, metavar=("OLDER", "NEWER"))
    parser.add_argument("--rank", type=int, help="zero-based optimum rank, default optima // 2")
    parser.add_argument("--objective", choices=("changed", "size", "occurrences"), default="changed")
    parser.add_argument("--emit", action="store_true", help="include attached file bytes as base64")
    args = parser.parse_args()
    if args.rank is not None and args.rank < 0:
        parser.error("rank must be nonnegative")
    try:
        before, after = map(read_snapshot, args.revisions)
        with reader() as binary:
            problem = SourceSpace(before, after, binary)
            out = run(problem, Grounded(problem, binary), args.objective, args.rank, args.emit)
    except (OverflowError, Infeasible) as exc:
        out = dict(status="unknown", reason=str(exc))
    print(json.dumps(dict(out, revisions=args.revisions), sort_keys=True))


if __name__ == "__main__":
    main()

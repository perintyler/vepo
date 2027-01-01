"""Synthesize a minimum-radius compromise between two attached Rust images."""

import argparse
import json

from attached_inverse import invert, lift, observe, satisfies
from attached_ordinal import fingerprint
from effect_spectrum import Budget
from line_edits import read_snapshot
from migration_check import require
from paired_radius import closest, recover
from repair_rules import labels, valid
from repair_sources import changed
from rust_observations import reader
from source_laws import Grounded
from source_lift import instance
from source_space import SourceSpace


DEFAULTS = ("70b281676775c0da461cb3fb926d25bfb08cf0ba", "d1d842d09b8d96d259c53bb8850b6d67fad241c5")


def donor(problem, image, work):
    a = problem.a
    x, _ = invert(a.atlas, image, a.source, a.rules, a.archive, work)
    for i, clause in a.gates.items():
        x[i] = satisfies(clause, x)
    return x


def audit(problem, inventory, images, sides, callers, chunks):
    a = problem.a
    reports, outputs = [], []
    obs = {i: q for i, (_, q, _) in enumerate(chunks)}
    for image, (start, end, bill, direct) in zip(images, sides, strict=True):
        work = Budget()
        model = lift(a.atlas, {i: start[i] for i in a.source}, a.archive)
        before = observe(a.atlas.paths, a.atlas.materialize(model), work)
        require(before == image)
        after, report = problem.audit(inventory, end)
        outputs.append(after)
        edits = labels(start, obs) ^ labels(end, obs)
        paths = changed(before, after)
        require(set(paths) == {chunks[i][0] for i in edits})
        flips = sorted(i for i in start if start[i] != end[i])
        require(bill == (len(paths), sum(chunks[i][2] for i in edits), len(flips)))
        reports.append(dict(start=sorted(i for i in start if start[i]),
                            end=sorted(i for i in end if end[i]), flips=flips,
                            changed_paths=paths, labelled_bytes=bill[1], edits=len(edits),
                            caller_changes=sorted(labels(start, callers) ^ labels(end, callers)),
                            inverse=work, witness=direct, source=report))
    require(outputs[0] == outputs[1])
    return dict(sides=reports, image=fingerprint(outputs[0]), distinct_from_donors=outputs[0] not in images)


def run(problem, inventory, mode, delay):
    code, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    work = Budget()
    images = [observe(problem.a.atlas.paths, src, work) for src in (problem.old, problem.new)]
    inputs = [donor(problem, image, work) for image in images]
    require(all(x.keys() == variables and valid(x, base) for x in inputs))
    out = dict(mapping=code, discovery=problem.discovery, grounding=inventory.discovery,
               parsing=inventory.parsing, inputs=work, delay=delay, variables=len(variables),
               observations=len(chunks), caller_count=len(callers))
    args = (*inputs, base, final, chunks)
    for name in ("physical", "visible"):
        if mode not in (name, "both"):
            continue
        budget = Budget()
        result = out[name] = dict(work=budget)
        try:
            bridge = closest(*args, name == "physical", budget, delay)
            if bridge is None:
                result.update(status="infeasible")
                continue
            sides = recover(*args, bridge)
            left, right = (s[1] for s in sides)
            gap = sum(left[i] != right[i] for i in variables)
            require(not bridge.physical or gap == 0)
            result.update(audit(problem, inventory, images, sides, callers, chunks))
            result.update(status="optimal", radius=bridge.radius, distances=bridge.pair,
                          frontier_runs=bridge.runs, endpoint_differences=gap)
        except OverflowError as exc:
            result.update(status="unknown", limit=str(exc))
    if mode == "both" and all(out[k]["status"] == "optimal" for k in ("physical", "visible")):
        gap = out["physical"]["radius"] - out["visible"]["radius"]
        require(0 <= gap <= out["visible"]["endpoint_differences"])
        out["radius_gap"] = gap
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revisions", nargs=2, default=DEFAULTS, metavar=("OLDER", "NEWER"))
    parser.add_argument("--mode", choices=("physical", "visible", "both"), default="both")
    parser.add_argument("--delay", type=int, default=2)
    args = parser.parse_args()
    if not 0 <= args.delay <= 16000:
        parser.error("delay outside 0 to 16000")
    try:
        before, after = map(read_snapshot, args.revisions)
        with reader() as binary:
            problem = SourceSpace(before, after, binary)
            out = run(problem, Grounded(problem, binary), args.mode, args.delay)
    except OverflowError as exc:
        out = dict(status="unknown", limit=str(exc))
    print(json.dumps(dict(out, revisions=args.revisions), sort_keys=True))


if __name__ == "__main__":
    main()

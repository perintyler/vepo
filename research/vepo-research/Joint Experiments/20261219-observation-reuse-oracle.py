"""Bounded observer oracle registered in 20261219-observation-reuse-plan.md."""

import itertools
import json
import sys

PATHS = ("a", "b", "c")
STATES = ("absent", "nonmatch", "match", "executable", "symlink", "unavailable")


def full_scan(view):
    hits = [(path, state == "executable") for path, state in zip(PATHS, view)
            if state in ("match", "executable")][:1]
    unavailable = [path for path, state in zip(PATHS, view) if state == "unavailable"]
    return hits, unavailable


def project(state):
    return {"match": "hit", "executable": "executable-hit",
            "unavailable": "unavailable"}.get(state, "none")


def emit(rows):
    hits = []
    unavailable = []
    for path, value in zip(PATHS, rows):
        if value == "unavailable":
            unavailable.append(path)
        if not hits and value in ("hit", "executable-hit"):
            hits.append((path, value == "executable-hit"))
    return hits, unavailable


def update(old_rows, new, footprint):
    rows = list(old_rows)
    for index in footprint:
        rows[index] = project(new[index])
    return emit(rows)


def clipped_rows(view):
    hits, unavailable = full_scan(view)
    rows = ["none"] * len(PATHS)
    for path, executable in hits:
        rows[PATHS.index(path)] = "executable-hit" if executable else "hit"
    for path in unavailable:
        rows[PATHS.index(path)] = "unavailable"
    return rows


def main():
    views = list(itertools.product(STATES, repeat=len(PATHS)))
    widths = [0] * (len(PATHS) + 1)
    clipped_failure = None
    clipped_mismatches = 0
    for old in views:
        old_rows = [project(state) for state in old]
        old_clipped = clipped_rows(old)
        for new in views:
            footprint = [i for i, (left, right) in enumerate(zip(old, new)) if left != right]
            widths[len(footprint)] += 1
            expected = full_scan(new)
            actual = update(old_rows, new, footprint)
            if actual != expected:
                raise AssertionError((old, new, footprint, expected, actual))
            clipped = update(old_clipped, new, footprint)
            if clipped != expected:
                clipped_mismatches += 1
                if clipped_failure is None:
                    clipped_failure = dict(old=old, new=new, expected=expected, observed=clipped)

    # Two observations of the same saved source after a transient loss.
    available = ("match", "absent", "absent")
    unavailable = ("unavailable", "absent", "absent")
    stale = update([project(state) for state in available], unavailable, [])
    assert stale != full_scan(unavailable)
    assert clipped_failure is not None
    print(json.dumps(dict(
        python=sys.version.split()[0],
        views=len(views),
        checked_pairs=sum(widths),
        pairs_by_footprint_width=widths,
        complete_footprint_mismatches=0,
        clipped_mismatches=clipped_mismatches,
        first_clipped_failure=clipped_failure,
        pure_availability_failure=dict(old=available, new=unavailable,
                                       expected=full_scan(unavailable), observed=stale),
        control_counts=[
            dict(changed_paths=width, cold_projections=3, fresh_full_scan_projections=3,
                 footprint_comparisons=3, fresh_incremental_projections=width, retained_rows=3)
            for width in (1, 3)
        ],
    ), indent=2))


if __name__ == "__main__":
    main()

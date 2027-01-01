"""Compare exact and endpoint-only coordinates for two named splices."""
import argparse
import json
from pathlib import Path
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("modules", type=Path)
    args = ap.parse_args()
    sys.path.insert(0, str(args.modules.resolve()))
    from line_order import Hunk
    from line_plan import compile_history

    pkg, func, one, two, three, four, five = ((0, i) for i in range(7))
    before = (
        (pkg, b"package p\n"), (func, b"func f() {\n"),
        (one, b"{\n"), (two, b"{\n"), (three, b"}\n"),
        (four, b"}\n"), (five, b"}\n"),
    )
    delete = (1, [Hunk((func, one, two), 1, 2)])
    insert = (2, [Hunk((three, four), 1, 1, (b"}\n",))])
    plan = compile_history([delete, insert])
    assert plan is not None and plan == compile_history([insert, delete])
    after = plan.apply(before)
    assert after is not None
    assert tuple(name for name, _ in after) == (pkg, func, two, three, (2, 0), four, five)
    first = b"".join(payload for _, payload in before)
    second = b"".join(payload for _, payload in after)
    prefix = len(before[0][1]) + len(before[1][1])
    changed = [offset for offset, (a, b) in enumerate(zip(first, second, strict=True)) if a != b]
    line_map = lambda data: [offset for offset, byte in enumerate(data) if byte == 10]
    endpoints = [prefix, prefix + 4]
    assert changed == [prefix + 2] and line_map(first) == line_map(second)
    assert all(first[index] == second[index] for index in endpoints)
    print(json.dumps({
        "base": first.decode("ascii"), "child": second.decode("ascii"),
        "changed": changed, "naive_endpoints": endpoints,
        "equal_length": len(first) == len(second), "lf_offsets": line_map(first),
        "required": sorted(plan.required), "surviving_names": [name for name, _ in after],
        "both_orders_agree": True,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

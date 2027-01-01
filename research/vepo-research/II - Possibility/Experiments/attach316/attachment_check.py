"""Check explicit module prefixes and payloads on a two-donor byte route."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from line_edits import _lines, read_snapshot
from migration_check import require
from order_blocks import Work
from visit_route import MODULE, REFS, replay, targets


ROOT = re.compile(r"crates/([^/]+)/src/(?:main|lib)\.rs")
SOURCE = re.compile(r"crates/[^/]+/src/.*\.rs")
PREFIX = re.compile(rb"(?<![\w:])(crate|vepo_\w+)::((?:[A-Za-z_]\w*::)+)")
IMPORT = re.compile(rb"^\s*(?:pub(?:\([^)]*\))?\s+)?use\s+")


def modules(state):
    """Trace from conventional roots and retain each logical name and file."""
    stack = []
    for p, buf in state.items():
        match = ROOT.fullmatch(p)
        if match and buf:
            stack.append(((match[1].replace("-", "_"),), p))
    files = set()
    names = {}
    while stack:
        name, p = stack.pop()
        require(p not in files and name not in names)
        names[name] = p
        files.add(p)
        buf = state[p]
        for match, choices in zip(MODULE.finditer(buf), targets(p, buf), strict=True):
            hits = [q for q in choices if state.get(q)]
            require(len(hits) == 1)
            stack.append((name + (match[1].decode(),), hits[0]))
    return names


def records(path, buf, names):
    """Find the longest recognized module prefix in each literal chain."""
    if not SOURCE.fullmatch(path):
        return
    for line in _lines(buf):
        for match in PREFIX.finditer(line):
            local = match[1] == b"crate"
            first = path.split("/")[1].replace("-", "_") if local else match[1].decode()
            parts = (first,) + tuple(match[2].decode().split("::")[:-1])
            for end in range(len(parts), 1, -1):
                if parts[:end] in names:
                    yield path, line, parts[:end], local, bool(IMPORT.match(line))
                    break


def check(old, new, plan):
    work = Work()
    names = {}
    for state in (old, new):
        table = modules(state)
        require(set(table.values()) == {p for p, b in state.items() if b and SOURCE.fullmatch(p)})
        for name, p in table.items():
            require(names.setdefault(name, p) == p)
    require(len(set(names.values())) == len(names))

    cache = {}

    def keys(path, buf):
        if (path, buf) not in cache:
            work.charge("prefix_bytes", len(buf))
            cache[path, buf] = set(records(path, buf, names))
        return cache[path, buf]

    baseline = set()
    for state in (old, new):
        for p, buf in state.items():
            baseline.update(keys(p, buf))

    previous = None
    payloads = []
    attached = []

    def observe(state):
        nonlocal previous
        table = modules(state)
        attached.append(len(table))
        for name, p in table.items():
            require(names.get(name) == p)
            active = keys(p, state[p])
            work.charge("prefix_checks", len(active))
            require(active <= baseline)
            for _, _, dest, _, _ in sorted(active):
                if dest not in table:
                    target = "::".join(dest)
                    raise ValueError(f"batch {len(payloads) + int(previous is not None)}, "
                                     f"{p} refers to detached {target}")
        if previous is not None:
            payloads.append(sum(len(buf) for p, buf in state.items() if buf != previous[p]))
        previous = state

    result = replay(old, new, plan, work, observe)
    result.update(prefix_keys=len(baseline), peak_bytes=max(payloads),
                  total_bytes=sum(payloads), attachments=attached)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("attached.json"))
    args = parser.parse_args()
    require(args.plan.stat().st_size <= 4_000_000)
    raw = args.plan.read_bytes()
    plan = json.loads(raw)
    require(plan["refs"] == REFS)
    try:
        result = check(*(read_snapshot(ref) for ref in REFS), plan)
    except (ValueError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(dict(result, sha256=sha256(raw).hexdigest()), sort_keys=True))


if __name__ == "__main__":
    main()

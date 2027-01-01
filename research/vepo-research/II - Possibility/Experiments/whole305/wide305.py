"""Replay path visits on inert Rust bytes from two pinned Vepo snapshots."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re

from line_edits import _HEAD, _USE, _lines, read_snapshot
from migration_check import require
from order_blocks import Work


REFS = ["6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b",
        "d6036f206787580a4b0f6d8548b43e1579589ecf"]
MODULE = re.compile(rb"(?m)^(?:pub(?:\([^)\n]+\))?[ \t]+)?mod[ \t]+([a-zA-Z_]\w*)[ \t]*;")


def targets(path, buf):
    """Unindented declarations and one checked path override in the pinned pair."""
    if not re.fullmatch(r"crates/[^/]+/src/.*\.rs", path):
        return
    p = PurePosixPath(path)
    base = p.parent if p.name == "mod.rs" or (
        len(p.parts) == 4 and p.name in {"main.rs", "lib.rs"}) else p.with_suffix("")
    for match in MODULE.finditer(buf):
        name = match[1].decode()
        if path == "crates/vepo-project/src/pnpm/mod.rs" and name == "platform":
            require(buf[:match.start()].endswith(b'#[path = "linux.rs"]' + b"\n"))
            yield (str(base / "linux.rs"),)
        else:
            yield str(base / (name + ".rs")), str(base / name / "mod.rs")


def versions(pair, spans, visits, work):
    """Walk both donor cursors. A signed visit removes or adds a fragment."""
    chunks = []
    cursors = [0, 0]
    require(2 <= visits <= 16)
    for sign, length in spans:
        work.charge("spans", 1, 100_000)
        require(type(sign) is int and abs(sign) <= visits)
        require(type(length) is int and length > 0)
        pieces = []
        for side in range(2):
            if (side == 0 and sign > 0) or (side == 1 and sign < 0):
                continue
            lo, hi = cursors[side], cursors[side] + length
            buf = pair[side]
            require(hi <= len(buf) and (hi == len(buf) or buf[hi-1:hi] == b"\n"))
            pieces.append(buf[lo:hi])
            cursors[side] = hi
        require(pieces[0] == pieces[-1])
        chunks.append((sign, pieces[0]))
    require(cursors == list(map(len, pair)))
    images = []
    for visit in range(1, visits+1):
        work.charge("assembled", sum(cursors))
        active = [b for sign, b in chunks if b and (
            sign == 0 or (abs(sign) <= visit) == (sign > 0))]
        require(all(b.endswith(b"\n") for b in active[:-1]))
        images.append(b"".join(active))
    require(images[-1] == pair[1])
    return images


def replay(old, new, plan, work, observe=None):
    paths = sorted(old.keys() | new.keys())
    buffers = [{p: d.get(p, b"") for p in paths} for d in (old, new)]
    batches = plan["batches"]
    require(type(batches) is list)
    require(plan["refs"] == REFS and 1 <= len(batches) <= 1000)
    visits = Counter()
    for row in batches:
        require(type(row) is list)
        require(all(type(i) is int and 0 <= i < len(paths) for i in row))
        require(1 <= len(row) == len(set(row)) <= 195)
        visits.update(row)
    require(set(visits) == {i for i, p in enumerate(paths) if buffers[0][p] != buffers[1][p]})
    spans = plan["fragments"]
    require(type(spans) is dict)
    require(set(spans) == {str(i) for i, n in visits.items() if n > 1})
    queues = {}
    for i, n in visits.items():
        pair = [d[paths[i]] for d in buffers]
        queues[i] = iter(versions(pair, spans[str(i)], n, work) if n > 1 else pair[1:])

    cache = {}

    def scan(state):
        decl = defaultdict(list)
        uses = set()
        for p, buf in state.items():
            if (p, buf) not in cache:
                work.charge("bytes", len(buf))
                sites = []
                for line in _lines(buf):
                    heads = {m.start(1) for m in _HEAD.finditer(line)}
                    for m in _USE.finditer(line):
                        work.charge("sites", 1, 1_000_000)
                        sites.append((m[1], m.start(1) in heads, line))
                cache[p, buf] = sites, list(targets(p, buf))
            sites, modules = cache[p, buf]
            work.charge("occurrences", len(sites))
            for options in modules:
                work.charge("modules", 1)
                require(sum(bool(state.get(q)) for q in options) == 1)
            for name, head, line in sites:
                if head:
                    decl[name].append((p, line))
                else:
                    uses.add((name, p, line))
        return decl, uses

    (a, left), (b, right) = map(scan, buffers)
    unique = {n for n in a.keys() | b.keys() if len(a[n]) <= 1 and len(b[n]) <= 1}
    allowed = {}
    for key in left | right:
        n = key[0]
        if n in unique and (key not in left or a[n]) and (key not in right or b[n]):
            allowed[key] = set((a[n] if key in left else []) + (b[n] if key in right else []))
    current = buffers[0].copy()
    if observe:
        observe(current.copy())
    for row in batches:
        for i in row:
            p = paths[i]
            value = next(queues[i])
            require(current[p] != value)
            current[p] = value
        decl, uses = scan(current)
        require(all(len(decl[n]) <= 1 for n in unique))
        require(uses <= left | right)
        for key in uses & allowed.keys():
            sites = decl[key[0]]
            require(len(sites) == 1 and sites[0] in allowed[key])
        if observe:
            observe(current.copy())
    require(current == buffers[1])
    return dict(paths=len(visits), peak=max(map(len, batches)), writes=sum(visits.values()),
                revisited=len(spans), batches=len(batches), obligations=len(allowed), work=work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("visits.json"))
    args = parser.parse_args()
    require(args.plan.stat().st_size <= 4_000_000)
    raw = args.plan.read_bytes()
    plan = json.loads(raw)
    require(plan["refs"] == REFS)
    result = replay(*(read_snapshot(ref) for ref in REFS), plan, Work())
    print(json.dumps(dict(result, sha256=sha256(raw).hexdigest()), sort_keys=True))


if __name__ == "__main__":
    main()

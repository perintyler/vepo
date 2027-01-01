"""Reconstruct a bounded monotone chunk family from the pinned Rust projections."""

from collections import defaultdict
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations, product
import os
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from attachment_check import modules, records
from line_edits import _HEAD, _USE, _lines
from migration_check import require
from trace_model import PACKAGES
from visit_route import MODULE, targets


KINDS = {
    "function_item", "impl_item", "struct_item", "enum_item", "trait_item",
    "type_item", "union_item", "mod_item", "use_declaration", "const_item",
    "static_item", "foreign_mod_item", "extern_crate_declaration",
}


def cuts(inputs, work):
    """Use only the two checksum-verified local Cargo archives."""
    require(0 < len(inputs) <= 320)
    result = defaultdict(set)
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        root = Path(tmp)
        for package, digest in PACKAGES.items():
            archive, = Path.home().glob(f".cargo/registry/cache/*/{package}.crate")
            require(sha256(archive.read_bytes()).hexdigest() == digest)
            with tarfile.open(archive) as tar:
                tar.extractall(root, filter="data")
        tree, rust = (root / name for name in PACKAGES)
        reader = root / "cuts"
        subprocess.run(["cc", "-O0", "-UNDEBUG", "-I", tree / "include", "-I", tree / "src",
                        "-I", rust / "src", Path(__file__).with_name("item_cuts.c"),
                        tree / "src/lib.c", rust / "src/parser.c", rust / "src/scanner.c",
                        "-o", reader], check=True)
        paths = []
        for i, buf in enumerate(inputs):
            require(0 < len(buf) < 2**21)
            work.charge("parse_bytes", len(buf))
            paths.append(root / str(i))
            paths[-1].write_bytes(buf)
        output = subprocess.check_output([reader, *paths], text=True)
    current = -1
    for row in output.splitlines():
        work.charge("parser_rows", 1, 200_000)
        tag, key, value = row.split()
        if tag == "file":
            current += 1
            require(current == int(key))
            work["parse_flags"] += int(value)
        elif tag == "cut" and key in KINDS:
            buf = inputs[current]
            end = int(value)
            require(0 < end <= len(buf) and buf[end-1] == 10)
            if buf[end:].strip():
                result[buf].add(end)
    require(current + 1 == len(inputs))
    return result


def segments(old, new, work):
    paths = sorted(old.keys() | new.keys())
    pairs = [(old.get(p, b""), new.get(p, b"")) for p in paths]
    endpoints = cuts([b for pair in pairs if pair[0] != pair[1] for b in pair if b], work)
    labels = []
    streams = []

    def split(buf):
        marks = sorted(endpoints[buf] | {0, len(buf)})
        return [buf[i:j] for i, j in zip(marks, marks[1:])]

    for i, (a, b) in enumerate(pairs):
        stream = []
        if a == b:
            stream.append((0, a))
        elif any(x and not x.endswith(b"\n") for x in (a, b)):
            labels.append(i)
            stream.extend([(-len(labels), a), (len(labels), b)])
        else:
            left, right = split(a), split(b)
            work.charge("alignment", len(left)*len(right))
            for op, x, y, u, v in SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
                if op == "equal":
                    stream.append((0, b"".join(left[x:y])))
                else:
                    for sign, chunks in ((-1, left[x:y]), (1, right[u:v])):
                        for chunk in chunks:
                            labels.append(i)
                            stream.append((sign*len(labels), chunk))
        for sign, expected in [(-1, a), (1, b)]:
            require(b"".join(buf for g, buf in stream if sign*g >= 0) == expected)
        streams.append(stream)
    require(len(labels) <= 15_000)
    return paths, labels, streams


def relation(old, new, paths, streams, work):
    """Compile the observer using only whole LF records and known module names."""
    tables = [modules(state) for state in (old, new)]
    names = tables[0] | tables[1]
    lookup = {p: name for name, p in names.items()}
    require(len(names) == len(lookup))
    require(all(names[k] == v for table in tables for k, v in table.items()))
    index = {p: i for i, p in enumerate(paths)}
    heads = defaultdict(list)
    uses = defaultdict(set)
    clauses = set()
    edges = defaultdict(set)
    links = []
    sources = defaultdict(set)

    def imply(guards, choices):
        if 0 in choices:
            return
        row = {-g for g in guards if g} | set(choices)
        if any(-x in row for x in row):
            return
        require(row and min(row) < 0 < max(row))
        work.charge("implications", 1, 200_000)
        clauses.add(tuple(sorted(row)))

    for p, stream in zip(paths, streams, strict=True):
        for g, buf in stream:
            work.charge("fragment_bytes", len(buf))
            for line in _lines(buf):
                declarations = {m.start(1) for m in _HEAD.finditer(line)}
                for m in _USE.finditer(line):
                    if m.start(1) in declarations:
                        heads[m[1]].append((g, p, line))
                    else:
                        uses[m[1], p, line].add(g)
            if p not in lookup:
                continue
            for match, options in zip(MODULE.finditer(buf), targets(p, buf), strict=True):
                q, = [q for q in options if q in index]
                require(lookup[q] == lookup[p] + (match[1].decode(),))
                edges[lookup[q]].add(g)
                imply([g], [v for v, b in streams[index[q]] if b])
            for key in records(p, buf, names):
                sources[key].add(g)

    unique = {n for n, sites in heads.items()
              if all(sum(sign*g >= 0 for g, _, _ in sites) <= 1 for sign in (-1, 1))}
    for name in unique:
        for (a, _, _), (b, _, _) in combinations(heads[name], 2):
            imply([a, b], [])
    for (name, _, _), guards in uses.items():
        if name not in unique:
            continue
        signatures = set()
        for sign in (-1, 1):
            if any(sign*g >= 0 for g in guards):
                sites = {(p, line) for g, p, line in heads[name] if sign*g >= 0}
                if not sites:
                    break
                signatures.update(sites)
        else:
            work["obligations"] += 1
            allowed = [g for g, p, line in heads[name] if (p, line) in signatures]
            for g in guards:
                imply([g], allowed)

    def ancestors(name):
        for end in range(2, len(name)+1):
            require(edges[name[:end]])
            yield edges[name[:end]]

    work["prefix_keys"] = len(sources)
    for (p, _, target, _, _), guards in sources.items():
        for selected in product(guards, *ancestors(lookup[p])):
            for choices in ancestors(target):
                work.charge("path_terms", 1, 200_000)
                imply(selected, choices)
    return sorted(clauses)


def recover(paths, labels, streams, clauses, plan):
    """Check each visit's fragment stream against the derived switch family."""
    visits = defaultdict(list)
    for t, row in enumerate(plan["batches"]):
        for i in row:
            visits[i].append(t)
    require(set(visits) == set(labels))
    times = {}
    for i, steps in visits.items():
        stream = streams[i]
        if len(steps) == 1:
            pairs = [(g, 1) for g, _ in stream if g]
        else:
            pairs = []
            for (g, buf), (visit, length) in zip(stream, plan["fragments"][str(i)], strict=True):
                require(length == len(buf))
                require((g == visit == 0) or (g*visit > 0 and abs(visit) <= len(steps)))
                if g:
                    pairs.append((g, abs(visit)))
        require({v for _, v in pairs} == set(range(1, len(steps)+1)))
        for g, v in pairs:
            require(labels[abs(g)-1] == i)
            require(times.setdefault(abs(g), steps[v-1]) == steps[v-1])
    require(len(times) == len(labels))
    for c in clauses:
        require(min(times[x] for x in c if x > 0) <= max(times[-x] for x in c if x < 0))
    return times

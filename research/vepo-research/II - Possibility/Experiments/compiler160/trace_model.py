"""Reconstruct a bounded family of spelling traces from trusted Rust inputs."""

from collections import defaultdict, deque
from functools import cache
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile

from acquisition import Catalog, Planner
from alignment import Budget, distance
from dispatch import dispatch
from line_edits import _lines, read_snapshot
from products import bits
from synthesis import _group


HERE = Path(__file__).resolve().parent
PRODUCT = "b86fc4720e1e573b607214f972d8aaae862d50c67921450d9caeda7454c122bf"
PACKAGES = {
    "tree-sitter-0.25.10": "78f873475d258561b06f1c595d93308a7ed124d9977cb26b148c2084a4a3cc87",
    "tree-sitter-rust-0.23.3": "ca8ccb3e3a3495c8a943f6c3fd24c3804c471fd7f4f16087623c7fa4c0068e8a",
}


def projections(spec):
    a, b, target = (read_snapshot(spec[k]) for k in ("old", "new", "target"))
    catalog = Catalog(a, b, target, spec["offers"])
    schedules = spec["schedules"]
    optional = sorted({tuple(k) for row in schedules for k in row})
    planner = Planner(catalog, optional, expected=spec["identity"])
    policy = dispatch(planner, schedules, spec["volume"], spec["ceiling"])
    # Conditional on positive responses throughout the default schedule.
    second = policy.next_batch(policy.identity, policy.first)
    product = policy.recover(policy.identity, policy.first, second)
    assert product.identity == PRODUCT and product.volume == 2028876595200
    paths = _group(catalog.family, target)
    choices = dict(zip(catalog.paths, product.choices, strict=True))
    budget = Budget()
    files = {}
    for path in sorted(a.keys() | b.keys()):
        local = []
        for x in choices.get(path, [0]):
            raw = b"".join(r for bit, q in paths[path] for r in q[bool(bit & x)])
            d = distance(_lines(raw), _lines(target.get(path, b"")), budget)
            local.append((d, x, raw))
        files[path] = [raw for _, _, raw in sorted(local)]
        assert len(set(files[path])) == len(local)
    return files


def build_reader(folder):
    for package, expected in PACKAGES.items():
        archive, = Path.home().glob(f".cargo/registry/cache/*/{package}.crate")
        if sha256(archive.read_bytes()).hexdigest() != expected:
            raise ValueError("unexpected parser archive")
        with tarfile.open(archive) as tar:
            tar.extractall(folder, filter="data")
    tree, rust = (folder / p for p in PACKAGES)
    reader = folder / "reader"
    subprocess.run(["cc", "-O0", "-I", tree / "include", "-I", tree / "src",
                    "-I", rust / "src", HERE / "trace_reader.c", tree / "src/lib.c",
                    rust / "src/parser.c", rust / "src/scanner.c", "-o", reader], check=True)
    return reader


def observe(files, stats, on_call=None):
    """Parse each variant once. Literal body bytes include the function header."""
    keys = [(p, i) for p, choices in files.items() for i in range(len(choices))]
    assert 0 < len(keys) <= 318
    demo = [b"fn demo() { x.y::<u8>(); outer::run(); fn here() { f(); } }\n", b"fn oops( {\n"]
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        reader = build_reader(Path(tmp))
        args = []
        for num, raw in enumerate([files[p][i] for p, i in keys] + demo):
            path = Path(tmp) / str(num)
            path.write_bytes(raw)
            args.append(path)
        run = subprocess.run([reader, *args], capture_output=True, check=True, text=True)
    stats["parser"] = run.stderr.strip()
    records = []
    controls = []
    for line in run.stdout.splitlines():
        tag, *values = line.split()
        if tag == "P":
            j, err = map(int, values)
            if j < len(keys):
                assert j == len(records)
                path, index = keys[j]
                raw = files[path][index]
                fields = {}
                records.append(fields)
                stats["parse_flags"] += err
                continue
        if j >= len(keys):
            controls.append(line)
        elif tag == "F":
            start, end, a, b, _ = map(int, values)
            assert 0 <= start <= a < b <= end <= len(raw) and start not in fields
            fields[start] = (raw[a:b], raw[start:end], set())
            stats["functions"] += 1
        else:
            assert tag == "C"
            owner, a, b, _ = map(int, values)
            assert 0 <= a < b <= len(raw)
            fields[owner][2].add(raw[a:b])
            if on_call is not None:
                on_call(path, raw, raw[a:b])
            stats["calls"] += 1
    assert controls == [f"P {len(keys)} 0", "F 0 59 3 7 0", "C 0 14 15 2", "C 0 32 35 1",
                        "F 39 57 42 46 0", "C 39 51 52 0", f"P {len(keys)+1} 1"]
    return compile_rows(files, zip(keys, records, strict=True))


def compile_rows(files, records):
    # Retain multiplicity and prove on this finite input that the bag
    # determines all recognized outgoing names, even under parse recovery.
    table = defaultdict(dict)
    for (path, index), fields in records:
        for name, body, calls in fields.values():
            slots = table[name].setdefault(path, [[] for _ in files[path]])
            slots[index].append((body, calls))
    ids = {name: 1 << i for i, name in enumerate(sorted(table))}
    rows = {}
    for name, providers in table.items():
        parts = {}
        for path, slots in providers.items():
            answers = {}
            options = []
            for slot in slots:
                bag = tuple(sorted(body for body, calls in slot))
                targets = {t for body, calls in slot for t in calls}
                edges = sum(ids.get(t, 0) for t in targets)
                assert answers.setdefault(bag, edges) == edges
                options.append((bag, edges))
            parts[path] = options
        rows[ids[name]] = parts
    return ids, rows


def graph(rows, possible, clamp=None):
    edges = {}
    for n, parts in rows.items():
        edges[n] = 0
        for path, options in parts.items():
            if clamp and path == clamp[0]:
                edges[n] |= options[clamp[1]][1]
                continue
            out = options[0][1]
            for _, targets in options[1:]:
                out = (out | targets) if possible else (out & targets)
            edges[n] |= out
    return edges


def propagate(edges, seeds, stats):
    """Reverse worklist. Only variable lookup results need to propagate."""
    parents = defaultdict(list)
    for root, targets in edges.items():
        for t in bits(targets):
            parents[t].append(root)
    labels = {n: n & seeds for n in edges}
    queue = deque(bits(seeds))
    queued = seeds
    while queue:
        n = queue.popleft()
        queued ^= n
        stats["parent_visits"] += len(parents[n])
        if stats["parent_visits"] > 50000000:
            raise OverflowError("propagation budget")
        for p in parents[n]:
            if labels[n] & ~labels[p]:
                labels[p] |= labels[n]
                if not queued & p:
                    queue.append(p)
                    queued |= p
    return labels


def classes(values):
    groups = defaultdict(int)
    for i, v in enumerate(values):
        groups[v] |= 1 << i
    return tuple(sorted(groups.values()))


def profiles(files, rows, stats, clamp=None):
    variable = [p for p in files if len(files[p]) > 1]
    changes = {n: {p: options for p, options in parts.items() if len(set(options)) > 1}
               for n, parts in rows.items()}
    seeds = sum(n for n, paths in changes.items() if paths)

    @cache
    def project(mask):
        columns = defaultdict(list)
        for n in bits(mask):
            for p, options in changes[n].items():
                if not clamp or p != clamp[0]:
                    columns[p].append(options)
        return tuple(classes(tuple(col[i][0] for col in columns[p])
                             for i in range(len(files[p]))) for p in variable)

    for possible in (False, True):
        labels = propagate(graph(rows, possible, clamp), seeds, stats)
        yield {n: project(mask) for n, mask in labels.items()}

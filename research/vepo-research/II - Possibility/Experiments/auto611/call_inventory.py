"""A syntactic contract for direct named Rust calls in the two donor revisions."""

from collections import Counter, defaultdict
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from migration_check import require
from trace_model import PACKAGES
from attached_inverse import invert, observe, satisfies
from attached_rules import TRUE
from attachment_check import modules
from donor_response import labels
from rust_screen import endpoint


def parse_calls(inputs, w):
    """Return filtered call and declaration records per byte buffer in order."""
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
                        "-I", rust / "src", Path(__file__).with_name("call_inventory.c"),
                        tree / "src/lib.c", rust / "src/parser.c", rust / "src/scanner.c",
                        "-o", reader], check=True)
        result = []
        for off in range(0, len(inputs), 300):
            paths = []
            for i, buf in enumerate(inputs[off:off+300]):
                w.charge("parse_bytes", len(buf))
                require(0 < len(buf) < 2**21)
                paths.append(root / str(i))
                paths[-1].write_bytes(buf)
            out = subprocess.check_output([reader, *paths], text=True)
            for line in out.splitlines():
                w.charge("rows", 1, 400000)
                if line.startswith("file "):
                    _, j, error = line.split()
                    require(int(j) + off == len(result))
                    w["flags"] += int(error)
                    result.append([])
                    continue
                kind, lo, hi, arity = line.split()
                require(kind in {"D", "C"} and result)
                name = inputs[len(result)-1][int(lo):int(hi)]
                if not re.fullmatch(rb"(?:r#)?[A-Za-z_]\w*(?:::(?:r#)?[A-Za-z_]\w*)*", name):
                    w["skip"] += 1
                    continue
                path = tuple(q.removeprefix("r#") for q in name.decode().split("::"))
                result[-1].append((kind, path, int(arity)))
        require(len(result) == len(inputs))
        return result


def donor_labels(problem, state, work):
    a = problem.a
    image = observe(a.atlas.paths, state, work)
    x, _ = invert(a.atlas, image, a.source, a.rules, a.archive, work)
    for i, args in a.gates.items():
        x[i] = satisfies(args, x)
    require(all(satisfies(c, x) for c in problem.clauses))
    return labels(problem.chunks, x)


def implications(chunks, j, providers):
    """Factor out the shared reach literal before disjoining provider guards."""
    r, g = chunks[j][2:4]
    reach = {chunks[i][2] for i in providers}
    require(len(reach) == 1)
    for head in (reach, {chunks[i][3] for i in providers}):
        row = ({-r, -g} | head) - {-TRUE}
        if TRUE not in row and not any(-k in row for k in row):
            yield tuple(sorted(row))


def discover(problem, work, newer=None, older=None):
    """Enforce a spelling and arity only if each applicable donor supports it."""
    chunks = problem.chunks
    atlas = problem.a.atlas
    streams = dict(zip(atlas.paths, atlas.streams))
    records = parse_calls([streams[p][t][1] for p, t, *_ in chunks], work)
    files = modules(problem.old) | modules(problem.new)
    inverse = {p: key for key, p in files.items()}
    targets = [donor_labels(problem, state, work) for state in (problem.old, problem.new)]
    names = defaultdict(set)
    calls = set()
    for j, items in enumerate(records):
        src = chunks[j][0]
        for kind, path, arity in items:
            if kind == "D":
                names[src, path[0], arity].add(j)
            else:
                dest = (src, path[0]) if len(path) == 1 else endpoint(path, inverse[src], files)
                if dest:
                    calls.add((j, *dest, arity, len(path) == 1))
    clauses = set()
    for j, p, name, arity, bare in sorted(calls):
        providers = names[p, name, arity]
        if providers and all(not t[j] or any(t[i] for i in providers) for t in targets):
            work["bare" if bare else "explicit"] += 1
            if older is not None and targets[0][j]:
                older.add(j)
            if newer is not None and targets[1][j]:
                newer.add(j)
            clauses.update(implications(chunks, j, providers))
    return records, sorted(clauses)


def reparse(image, records, chunks, model, work):
    actual = parse_calls(list(image.values()), work)
    found = Counter((p, item) for p, rows in zip(image, actual, strict=True) for item in rows)
    live = labels(chunks, model)
    expected = Counter((chunks[j][0], item) for j, rows in enumerate(records)
                       if live[j] for item in rows)
    require(found == expected)
    return sum(found.values())

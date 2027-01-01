"""Recover two pinned function dictionaries and per-file weighted query profiles."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from line_edits import read_snapshot
from trace_model import PACKAGES
from visit_route import REFS
from watch_family import DIGESTS


def require(condition):
    if not condition:
        raise ValueError("invalid spelling certificate")


def names_by_path(reader, tmp, files):
    paths = []
    data = list(files.values())
    for i, buf in enumerate(data):
        path = tmp / str(i)
        path.write_bytes(buf)
        paths.append(path)
    result = subprocess.check_output([reader, *paths], text=True)
    seen = Counter()
    for line in result.splitlines():
        i, a, b = map(int, line.split())
        require(0 <= i < len(data) and 0 <= a < b <= len(data[i]))
        key = data[i][a:b]
        if re.fullmatch(rb"[a-zA-Z_]\w*", key):
            seen[i, key] += 1
    by_file = [set() for _ in data]
    for (i, key), count in seen.items():
        if count == 1:
            by_file[i].add(key)
    return dict(zip(files, by_file, strict=True))


def names(reader, tmp, files):
    return set().union(*names_by_path(reader, tmp, files).values())


def recover_by_path():
    """Keep projected paths and content identities, including files without names."""
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as folder:
        tmp = Path(folder)
        for name, expected in PACKAGES.items():
            archive, = Path.home().glob(f".cargo/registry/cache/*/{name}.crate")
            require(sha256(archive.read_bytes()).hexdigest() == expected)
            with tarfile.open(archive) as tar:
                tar.extractall(tmp, filter="data")
        tree, rust = (tmp / name for name in PACKAGES)
        reader = tmp / "spelling"
        subprocess.run(["cc", "-O0", "-UNDEBUG", "-I", tree / "include", "-I", tree / "src",
                        "-I", rust / "src", Path(__file__).with_name("spelling_keys.c"),
                        tree / "src/lib.c", rust / "src/parser.c", rust / "src/scanner.c",
                        "-o", reader], check=True)
        dictionaries, counts = [], []
        for ref, digest in zip(REFS, DIGESTS, strict=True):
            files = read_snapshot(ref)
            pairs = sorted((p, sha256(b).hexdigest()) for p, b in files.items())
            require(sha256(json.dumps(pairs).encode()).hexdigest() == digest)
            dictionaries.append((dict(pairs), names_by_path(reader, tmp, files)))
            counts.append({p: Counter(re.findall(rb"\b([a-zA-Z_]\w*)[ \t]*\(", buf))
                           for p, buf in files.items()})
    require([sum(c.total() for c in rows.values()) for rows in counts] == [65205, 90541])
    return dictionaries, counts


def recover_files():
    dictionaries, counts = recover_by_path()
    profile = defaultdict(Counter)
    for row in counts[-1].values():
        for key, n in row.items():
            profile[len(key)][key] += n
    return dictionaries, profile


def recover():
    dictionaries, profile = recover_files()
    old, new = (set().union(*row.values()) for _, row in dictionaries)
    require((len(old), len(new), len(old ^ new)) == (1161, 1763, 642))
    return old, new, profile

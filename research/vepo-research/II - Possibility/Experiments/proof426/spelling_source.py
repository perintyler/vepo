"""Recover two pinned function dictionaries and one weighted query profile."""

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


def names(reader, tmp, files):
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
    return {key for (_, key), count in seen.items() if count == 1}


def recover():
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
        dictionaries = []
        for ref, digest in zip(REFS, DIGESTS, strict=True):
            files = read_snapshot(ref)
            pairs = sorted((p, sha256(b).hexdigest()) for p, b in files.items())
            require(sha256(json.dumps(pairs).encode()).hexdigest() == digest)
            dictionaries.append(names(reader, tmp, files))
    profile = defaultdict(Counter)
    for buf in files.values():
        for m in re.finditer(rb"\b([a-zA-Z_]\w*)[ \t]*\(", buf):
            profile[len(m[1])][m[1]] += 1
    require(sum(sum(c.values()) for c in profile.values()) == 90541)
    old, new = dictionaries
    require((len(old), len(new), len(old ^ new)) == (1161, 1763, 642))
    return old, new, profile

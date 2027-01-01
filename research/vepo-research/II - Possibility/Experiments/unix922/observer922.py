"""Compile one isolated offline Syn reader and check positioned occurrences."""

from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
from struct import pack
import subprocess
from tempfile import TemporaryDirectory
import tomllib

from migration_check import require


MANIFEST = """
[package]
name = "source_observations"
version = "0.0.0"
edition = "2021"
publish = false

[[bin]]
name = "source_observations"
path = "reader.rs"

[dependencies]
syn = {version = "=3.0.10", default-features = false, features = ["parsing", "full", "visit"]}
proc-macro2 = {version = "=1.0.107", default-features = false, features = ["span-locations"]}
unicode-ident = "=1.0.27"

[profile.dev]
debug = false
incremental = false

[workspace]
"""

ARCHIVES = {
    "syn-3.0.10": "4ae9ccbea3a7b0b09443036490c8f34a8b1b760fd345e5c0dae0aac718faea79",
    "proc-macro2-1.0.107": "985e7ec9bb745e6ce6535b544d84d6cd6f7ad8bd711c398938ae983b91a766d9",
    "unicode-ident-1.0.27": "a2c754d6c33795a1c324727428e5a7dedb5b06195f9890bdbcba760d3e246563",
}


@contextmanager
def reader():
    """Separate intermediates too. A shared build cache can reuse a stale binary."""
    cache = Path.home() / ".cargo/registry/cache"
    for package, digest in ARCHIVES.items():
        archive, = cache.glob(f"*/{package}.crate")
        require(sha256(archive.read_bytes()).hexdigest() == digest)
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        root = Path(tmp)
        (root / "Cargo.toml").write_text(MANIFEST)
        (root / "reader.rs").write_bytes(Path(__file__).with_name("observe922.rs").read_bytes())
        env = dict(os.environ, CARGO_BUILD_BUILD_DIR=str(root / "work"),
                   CARGO_TARGET_DIR=str(root / "target"))
        subprocess.run(["cargo", "generate-lockfile", "--offline", "-q"],
                       cwd=root, env=env, check=True)
        packages = tomllib.loads((root / "Cargo.lock").read_text())["package"]
        resolved = {p["name"]+"-"+p["version"]: p["checksum"] for p in packages if "source" in p}
        require(resolved == ARCHIVES and len(packages) == 1+len(resolved))
        subprocess.run(["cargo", "build", "--offline", "--locked", "-j1", "-q"],
                       cwd=root, env=env, check=True)
        require((root / "work").is_dir())
        yield root / "target/debug/source_observations"


def parse(binary, buffers, work, mode):
    data = bytearray()
    for buf in buffers:
        require(0 < len(buf) < 2**21 and b'\r' not in buf and not buf.startswith(b'\xef\xbb\xbf'))
        work.charge("source_bytes", len(buf))
        data.extend(pack("<I", len(buf)))
        data.extend(buf)
    data.extend(bytes(4))
    p = subprocess.run([binary, mode],input=data,capture_output=True)
    if p.returncode: raise ValueError(p.stderr[-500:])
    output=p.stdout
    stats=[tuple(map(int,s.split())) for s in p.stderr.splitlines()]
    assert len(stats)==len(buffers)
    for row in stats:
        for t,v in zip(('yes','no','other','cfg_attr','items'),row,strict=True):
            work.charge(t,v)
    require(len(output) <= 80_000_000)
    table = []
    for line in output.decode().splitlines():
        work.charge("records", 1, 400000)
        if line.startswith("file "):
            require(line == "file 0")
            table.append([])
            continue
        kind, lo, hi, size, name = line.split()
        lo, hi, size = int(lo), int(hi), int(size)
        require(table and 0 <= lo < hi <= len(buffers[len(table)-1]))
        parts = tuple(s.removeprefix("r#") for s in name.split("::"))
        require(kind in {"A", "C", "D", "E", "G", "I", "R", "S", "U"})
        if kind in {"A", "D", "S"}:
            raw = buffers[len(table)-1][lo:hi]
            require(raw.decode().removeprefix("r#") == parts[0])
        if kind not in {"A", "C"}:
            require(0 < size <= len(parts))
        table[-1].append((kind, lo, hi, size, parts))
    require(len(table) == len(buffers))
    return table


def check_positions(groups, chunks, records, actual):
    """Include occurrence multiplicity and exact translated byte ranges."""
    for ids, found in zip(groups, actual, strict=True):
        expected = Counter()
        offset = 0
        for j in ids:
            for kind, lo, hi, size, names in records[j]:
                expected[kind, lo+offset, hi+offset, size, names] += 1
            offset += chunks[j][4]
        require(Counter(found) == expected)


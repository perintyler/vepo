"""Read direct Rust items and use declarations from pinned grammar archives."""

from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from migration_check import require
from trace_model import PACKAGES


TYPE_KINDS = {"struct_item", "union_item", "enum_item", "trait_item", "type_item", "mod_item"}
VALUE_KINDS = {"function_item", "const_item", "static_item"}


def _parse_item(line, buf, names, uses, w):
    if line.startswith("use "):
        _, lo, hi, error = line.split()
        if error != "0":
            w["bad_use"] += 1
        else:
            uses.append(buf[int(lo):int(hi)])
        return
    tag, kind, lo, hi, start, end, error = line.split()
    require(tag == "name")
    if error != "0":
        w["bad_items"] += 1
        return
    if kind not in TYPE_KINDS | VALUE_KINDS:
        w["other"] += 1
        return
    name = buf[int(lo):int(hi)].removeprefix(b"r#")
    if name == b"_" or not re.fullmatch(rb"[a-zA-Z_]\w*", name):
        w["omit"] += 1
        return
    ns = "type" if kind in TYPE_KINDS else "value"
    names.append((ns, name.decode(), kind, int(start), int(end)))


def read_inventory(inputs, w):
    """Return one (declarations, raw uses) pair per byte buffer in order."""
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
                        "-I", rust / "src", Path(__file__).with_name("rust_inventory.c"),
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
                    result.append(([], []))
                else:
                    _parse_item(line, inputs[len(result)-1], *result[-1], w)
        require(len(result) == len(inputs))
        return result

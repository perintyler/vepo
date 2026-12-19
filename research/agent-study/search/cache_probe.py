"""Test a private per-run binary cache with mandatory fresh replay."""

import hashlib
import json
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

lab = Path(__file__).resolve().parent
# Reuse the measured source generator verbatim without changing its oracle hash.
source = (
    (lab / "probe.py").read_text().split("with tempfile.TemporaryDirectory() as d:")[0]
)
ns = {"__file__": str(lab / "probe.py")}
exec(compile(source, "probe.py", "exec"), ns)
code = ns["code"]
policy, folder, mode = sys.argv[1:]
key = hashlib.sha256(code.encode()).hexdigest()
cache = Path(folder)
exe = cache / key
t = time.monotonic()
with tempfile.TemporaryDirectory() as tmp:
    if policy == "warm" and mode != "replay":
        manifest = json.loads((cache / "index.json").read_text())
        if manifest[key] != hashlib.sha256(exe.read_bytes()).hexdigest():
            sys.exit(2)
        origin = "hit"
    else:
        if policy != "prime":
            exe = Path(tmp) / "probe"
        p = sp.run(
            ["rustc", "--edition=2021", "-", "-o", str(exe)], input=code, text=True
        )
        if p.returncode:
            sys.exit(2)
        origin = "build"
    print(
        json.dumps(dict(origin=origin, key=key, seconds=time.monotonic() - t)),
        flush=True,
    )
    if policy == "prime":
        sys.exit(0)
    p = sp.run([str(exe), mode])
    if p.returncode == 101:
        print("LAB_ASSERT")
    sys.exit({0: 0, 101: 1}.get(p.returncode, 2))

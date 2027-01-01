#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

VEPO = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/work/m.noindex/vepo-perf/target/release/vepo")
EXPECTED_B = "WHO = 'from-b'\n"

INSPECT_CODE = r"""
import json, os, struct, pathlib
p = pathlib.Path('mypkg/__init__.py')
disk_src = p.read_text()
st = p.stat()
pycaches = sorted(str(x) for x in pathlib.Path('mypkg').rglob('*.pyc'))
pre_hdr = None
if pycaches:
    raw = pathlib.Path(pycaches[0]).read_bytes()[:16]
    pre_hdr = list(struct.unpack('<4I', raw)) if len(raw) == 16 else None
import mypkg
post_hdr = None
if mypkg.__cached__ and os.path.exists(mypkg.__cached__):
    raw2 = pathlib.Path(mypkg.__cached__).read_bytes()[:16]
    post_hdr = list(struct.unpack('<4I', raw2)) if len(raw2) == 16 else None
print(json.dumps({
    'cwd': os.getcwd(),
    'who': mypkg.WHO,
    'disk_src': disk_src,
    '__file__': mypkg.__file__,
    '__cached__': mypkg.__cached__,
    'src_size': st.st_size,
    'src_mtime_ns': st.st_mtime_ns,
    'src_mtime_s': int(st.st_mtime),
    'pre_pycaches': pycaches,
    'pre_pyc_hdr': pre_hdr,
    'post_pyc_hdr': post_hdr,
}))
"""


def run_probe(delay_s=0.0, fresh_slot=False, trials=5):
    print(f"\n=== Probe: delay={delay_s}s fresh_slot={fresh_slot} trials={trials} ===", flush=True)
    stale_count = 0
    for t in range(trials):
        root = Path(tempfile.mkdtemp(prefix="py-stale-probe-"))
        repo = root / "repo"
        state = root / "state"
        repo.mkdir()
        state.mkdir()
        env = dict(os.environ)
        env.update(
            VEPO_NO_SHIM="1",
            VEPO_LAZY_SLOT="0",
            VEPO_SKELETON_DIR=str(state / "sk.noindex"),
            VEPO_CACHE_DIR=str(state / "cache"),
            VEPO_INDEX_DIR=str(state / "index"),
            VEPO_DEP_CACHE_DIR=str(state / "deps"),
            VEPO_EVENTS_DIR=str(state / "events"),
        )
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "t@e.com"], cwd=repo, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "t"], cwd=repo, check=True, capture_output=True)
        (repo / "pyproject.toml").write_text('[project]\nname = "mypkg"\n')
        (repo / "mypkg").mkdir()
        (repo / "mypkg/__init__.py").write_text("WHO = 'host'\n")
        subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)
        subprocess.run([VEPO, "init"], cwd=repo, env=env, check=True, capture_output=True)
        subprocess.run([VEPO, "new", "py-a"], cwd=repo, env=env, check=True, capture_output=True)
        subprocess.run([VEPO, "new", "py-b"], cwd=repo, env=env, check=True, capture_output=True)
        subprocess.run([VEPO, "edit", "py-a", "mypkg/__init__.py", "--stdin"], cwd=repo, env=env, input="WHO = 'from-a'\n", text=True, check=True, capture_output=True)
        subprocess.run([VEPO, "edit", "py-b", "mypkg/__init__.py", "--stdin"], cwd=repo, env=env, input=EXPECTED_B, text=True, check=True, capture_output=True)

        if delay_s == 0.0:
            frac = time.time() % 1.0
            if frac > 0.5:
                time.sleep(1.05 - frac)

        ra = subprocess.run([VEPO, "run", "--no-capture", "py-a", "--", "python3", "-c", INSPECT_CODE], cwd=repo, env=env, text=True, capture_output=True, check=True)
        if fresh_slot:
            shutil.rmtree(state / "sk.noindex", ignore_errors=True)
        if delay_s > 0:
            time.sleep(delay_s)
        rb = subprocess.run([VEPO, "run", "--no-capture", "py-b", "--", "python3", "-c", INSPECT_CODE], cwd=repo, env=env, text=True, capture_output=True, check=True)

        ja = json.loads(ra.stdout.strip())
        jb = json.loads(rb.stdout.strip())
        is_stale = jb["who"] != "from-b"
        disk_ok = jb["disk_src"] == EXPECTED_B
        if is_stale:
            stale_count += 1
        same_slot = ja["cwd"] == jb["cwd"]
        print(
            "  trial %d: A.who=%s B.who=%s same_slot=%s B.disk_ok=%s A.sec=%s B.sec=%s B.pre_pyc=%s B.pre_hdr=%s"
            % (t, ja["who"], jb["who"], same_slot, disk_ok, ja["src_mtime_s"], jb["src_mtime_s"], jb["pre_pycaches"], jb["pre_pyc_hdr"]),
            flush=True,
        )
        if is_stale:
            print("    STALE DETAIL A:", json.dumps(ja), flush=True)
            print("    STALE DETAIL B:", json.dumps(jb), flush=True)
        shutil.rmtree(root, ignore_errors=True)
    print(f"  => stale={stale_count}/{trials}", flush=True)


if __name__ == "__main__":
    print("timestamp_utc:", datetime.now(timezone.utc).isoformat())
    print("vepo:", VEPO)
    run_probe(delay_s=0.0, fresh_slot=False, trials=5)
    run_probe(delay_s=1.2, fresh_slot=False, trials=3)
    run_probe(delay_s=0.0, fresh_slot=True, trials=3)

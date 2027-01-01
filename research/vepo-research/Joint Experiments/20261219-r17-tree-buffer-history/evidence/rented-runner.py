import hashlib
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import time

root = pathlib.Path.cwd()
revision, archive_digest = sys.argv[1:]
archive = root / "source.tar.gz"
assert hashlib.sha256(archive.read_bytes()).hexdigest() == archive_digest
shutil.unpack_archive(str(archive), str(root))
manifest = json.loads((root / "manifest.json").read_text())
assert revision == manifest["revision"]
source = root / "tree"
files = {str(p.relative_to(source)) for p in source.rglob("*") if p.is_file()}
assert files == set(manifest["files"])
for relative, receipt in manifest["files"].items():
    path = source / relative
    assert not path.is_symlink()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt["sha256"], relative
    assert bool(path.stat().st_mode & 0o111) == receipt["executable"], relative
print("verified", revision, len(files), "archive", archive_digest, flush=True)

env = dict(os.environ)
env["CARGO_TARGET_DIR"] = str(root / "target")
env["CARGO_BUILD_JOBS"] = "2"
env["CARGO_NET_OFFLINE"] = "false"
cargo = pathlib.Path.home() / ".cargo/bin/cargo"
rust = pathlib.Path.home() / ".cargo/bin/rustc"
print(subprocess.check_output([str(rust), "--version"], text=True).strip(), flush=True)
command = [str(cargo), "test", "--locked", "-p", "vepo-direct",
           "source::cache_tests::", "--", "--test-threads=1", "--nocapture"]
with (root / "test.log").open("w") as output:
    print("configured_delta=" + revision, file=output, flush=True)
    process = subprocess.Popen(command, cwd=source, env=env, stdout=output, stderr=subprocess.STDOUT,
                               start_new_session=True)
    limit = time.monotonic() + 420
    while process.poll() is None:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            used_kib = int(subprocess.check_output(["du", "-sk", str(root)], text=True).split()[0])
            if used_kib > 5 * 1024 * 1024 or time.monotonic() > limit:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                print("bounded runner stop", used_kib, flush=True)
                sys.exit(124)
    result = process.returncode
digest = hashlib.sha256((root / "test.log").read_bytes()).hexdigest()
print("test exit", result, "log sha256", digest, flush=True)
(root / "exit.code").write_text(str(result) + "\n")
sys.exit(result)

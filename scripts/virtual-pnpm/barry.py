"""Exercise SDK invalidation on a disposable Barry store, retaining private Deltas.

Run python3 barry.py /path/to/vepo INSTALLATION BASE_DELTA in the Linux repo.
Use the same preparation as the gateway example. Run separately from timing.
"""
import json
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time


def main(binary, installation, base):
    prefix = "sdk-" + secrets.token_hex(5)

    def call(*args, data=None):
        return subprocess.check_output([binary, *args], text=True, input=data)

    def read(name, path):
        return json.loads(call("read", name, path, "--json"))

    source = "sdk/src/logging/index.ts"
    original = read(base, source)
    pinned = original["delta_id"]

    def author(role, path, content):
        name = prefix + "-" + role
        call("fork", pinned, name)
        call("edit", name, path, "--stdin", "--expected-delta-id", pinned, data=content)
        saved = read(name, path)
        assert saved["content"] == content
        print(role, saved["delta_id"], flush=True)
        return saved["delta_id"]

    def run(name, command, shared=True):
        flags = ["--sdk-build"] if shared else []
        return [binary, "run", name, "--installation", installation, "--no-capture",
                *flags, "--", "sh", "-ec", command]

    lock = "pnpm-lock.yaml"
    changed = author("lock", lock, read(pinned, lock)["content"] + "\n# changed\n")
    rejected = subprocess.run(run(changed, "echo unexpected"), text=True, capture_output=True)
    assert rejected.returncode and "installation input changed" in rejected.stderr and not rejected.stdout
    print("refused changed lockfile", flush=True)

    # Stop a producer after it wrote output and before a successful exit.
    pending = author("interrupt", "sdk/scripts/build.mjs", """
import * as fs from "node:fs";
fs.mkdirSync("sdk/dist");
fs.writeFileSync("sdk/dist/partial", "unfinished");
fs.writeFileSync(".ready-INTERRUPT", "");
setInterval(() => {}, 1000);
""".replace("INTERRUPT", prefix))

    def interrupt(name, command, cancel):
        proc = subprocess.Popen(run(name, command), text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 300
            while proc.poll() is None and time.monotonic() < deadline:
                marker = next(Path(".vepo/pnpm-runs").glob(f"vepo-*/root/.ready-{prefix}"), None)
                if marker:
                    if cancel:
                        proc.terminate()
                    else:
                        current = read(name, source)["delta_id"]
                        call("edit", name, "late.txt", "--stdin", "--expected-delta-id", current, data="newer")
                        marker.unlink()
                    break
                time.sleep(.1)
            else:
                raise RuntimeError("no ready marker", proc.communicate(timeout=5))
            out, err = proc.communicate(timeout=180)
            reason = "cancelled" if cancel else "stale virtual result"
            assert proc.returncode and reason in err and not out, (out, err)
            print(reason, name, flush=True)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=60)

    entry = Path(".vepo/sdk-builds") / installation
    before = entry.read_bytes() if entry.exists() else None
    interrupt(pending, "echo unexpected", True)
    assert (entry.read_bytes() if entry.exists() else None) == before

    config = "sdk/tsconfig.build.json"
    config_text = read(pinned, config)["content"]
    assert config_text.count('"declarationMap": true') == 1
    inputs = [
        author("export", source, original["content"] + '\nexport { probe } from "./vepo-probe.js";\n'),
        author("file", "sdk/src/logging/vepo-probe.ts", "export const probe = 42;\n"),
        author("config", config, config_text.replace('"declarationMap": true', '"declarationMap": false')),
    ]
    name = prefix + "-merged"
    call("compose", *inputs, "--as", name, "--fail-on-conflict")
    revision = read(name, source)["delta_id"]
    probe = """
test ! -e sdk/dist/logging/index.d.ts.map
grep -q probe sdk/dist/logging/index.d.ts
node --input-type=module -e 'import {probe} from "./sdk/dist/logging/index.js"; if(probe !== 42) process.exit(1)'
find sdk/dist -type f -print0 >/tmp/files
sort -z /tmp/files | xargs -0 sha256sum >/tmp/sums
sha256sum /tmp/sums
"""
    # Prime with the original build so changes must invalidate it.
    subprocess.run(run(pinned, "test -f sdk/dist/logging/index.d.ts.map"), check=True)
    fresh = subprocess.check_output(run(revision, "node sdk/scripts/build.mjs\n" + probe, False), text=True)
    rebuilt = subprocess.run(run(revision, probe), check=True, text=True, capture_output=True)
    assert re.fullmatch(r"[0-9a-f]{64}  /tmp/sums\n", fresh)
    assert fresh == rebuilt.stdout and "reuse=false" in rebuilt.stderr
    print(rebuilt.stderr.strip(), fresh.strip(), flush=True)
    interrupt(name, f"touch .ready-{prefix}; while test -f .ready-{prefix}; do sleep .1; done", False)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4 or sys.platform != "linux":
        raise SystemExit(__doc__)
    main(*sys.argv[1:])

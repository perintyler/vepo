"""Audit the recorded work counts. Optionally recheck against the original store."""
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

if not __debug__:
    raise SystemExit("Run without -O")
rows = [json.loads(line) for line in Path(__file__).with_name("trace.jsonl").read_text().splitlines()]
assert len(rows) == len({r["pin"] for r in rows}) == 32
seen = defaultdict(set)
counts = defaultdict(Counter)
for r in rows:
    runner = r["runner"]
    keys = {(Path(path).suffix, digest) for path, digest in r["files"]}
    assert len(keys) == r["fresh"]
    if runner != "oneshot":
        # The recorded sessions fit without eviction. Rust and Python are
        # the only grammars in this trace and each has one extension.
        assert r["parses"] == len(keys - seen[runner])
        seen[runner].update(keys)
    if runner in ("vepo-g2", "vepo-third"):
        assert r["pools"] == 0
    for group in (runner, (runner, r["kind"])):
        counts[group].update(requests=1, fresh=len(keys),
                             served=len(keys) if runner == "oneshot" else r["parses"])
    if len(sys.argv) == 2:
        args = [sys.argv[1], "syntax", "--json", "--delta", r["pin"]]
        result = subprocess.run(args + [p for p, _ in r["files"]], capture_output=True)
        assert result.returncode == ["clean", "parse_error"].index(r["status"])
        report = json.loads(result.stdout)
        assert report["results"][0]["delta_id"] == r["pin"]
        data = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(data).hexdigest() == r["report_sha256"]
for group, totals in counts.items():
    print(group, dict(totals))

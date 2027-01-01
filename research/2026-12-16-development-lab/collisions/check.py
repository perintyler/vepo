"""Replay the paired edits and measure admissions directly."""
import hashlib
import json
import sys

from fixture import CASES, JITTER, ROOT, config, receive, send
from predict import predict


def replay(branches, last_delay=0):
    gaps, keep = config(*branches)
    failures = {}
    for jitter in JITTER:
        arrivals = send(gaps, jitter)
        arrivals[-1] += last_delay
        accepted = receive(keep, arrivals)
        if len(accepted) != 1:
            failures[jitter] = (arrivals, accepted)
    label = "+".join(branches) or "base"
    print(f"{label} last_delay={last_delay} duplicates={len(failures)}/{len(JITTER)}")
    for jitter, (arrivals, accepted) in failures.items():
        print(f"  jitter={jitter} arrivals={arrivals} admissions={accepted}")
    return failures


if __name__ == "__main__":
    frozen = (ROOT / "forecast.json").read_bytes()
    if sys.flags.optimize or hashlib.sha256(frozen).hexdigest() != sys.argv[1]:
        raise SystemExit("Require normal Python and the frozen SHA-256 argument")
    if predict().encode() != frozen:
        raise SystemExit("Inputs or forecast changed")
    expected = json.loads(frozen)["paired_predictions"]
    for single in ((), ("shorter",), *((name,) for name in CASES)):
        assert not replay(single)
    for name in CASES:
        failures = replay(("shorter", name))
        row = expected[name]
        assert bool(failures) == row["duplicate"]
        if failures:
            assert tuple(row["jitter_to_check"]) in failures
    print("Both predictions matched. Trying a final delivery one tick late.")
    for single in ((), ("shorter",), ("near",)):
        assert not replay(single, last_delay=1)
    assert replay(("shorter", "near"), last_delay=1)

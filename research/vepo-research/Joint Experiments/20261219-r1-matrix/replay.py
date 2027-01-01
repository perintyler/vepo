"""Compare the bounded ancestry and observer fixtures on the four binaries."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

from run import ARMS, digest

FIXTURES = {
    "ancestry.py": "9ff3378685e09950c1fe9fe3cf618df432a2b59fb65343a35a23d3f187725f6d",
    "observer.py": "a99206a860596992d0a87bdb5e13c84a15085b43ffe2f18a5e132db030b804b7",
    "observer.expected.json": "d076c3bd982832d6f7487c4bc44538a9dcd4671eff98145b70e8ba2f6d6fcc54",
}


def native(argv, cwd, output):
    env = dict(os.environ, VEPO_DATA_DIR=str(output.with_suffix(".events")))
    with output.open("w") as stdout, output.with_suffix(".stderr").open("w") as stderr:
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdout=stdout,
                                stderr=stderr, start_new_session=True)
        try:
            code = proc.wait(timeout=120)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
    if code:
        raise SystemExit(f"{output.name} exited {code}; see raw output")
    return json.loads(output.read_text())


def ancestry_observations(replay):
    stable = {}
    for fixture in ("clean", "repair"):
        reports = replay[fixture]["observations"]
        cases = {}
        for name, report in reports.items():
            view = {key: value for key, value in report.items() if key != "planner"}
            for conflict in view.get("conflicts", []):
                # The original fixture already checks exact-ID ordering within
                # each arm. Compare attributed sides across fresh IDs by alias.
                conflict["sides"] = sorted(conflict["sides"], key=lambda side: side["delta_id"])
            cases[name] = view
        stable[fixture] = cases
    return stable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    fixtures = args.fixtures.resolve()
    binaries = args.binaries.resolve()
    out = args.output.resolve()
    out.mkdir()
    for name, fingerprint in FIXTURES.items():
        assert digest(fixtures / name) == fingerprint, name
    builds = json.loads((binaries / "builds.json").read_text())
    control = None
    summary = {}
    for arm in ARMS:
        binary = binaries / (arm + ".vepo")
        assert digest(binary) == builds["arms"][arm]["sha256"], arm
        ancestry = native([sys.executable, "-B", str(fixtures / "ancestry.py"), str(binary)],
                          fixtures, out / (arm + ".ancestry.json"))
        assert ancestry["binary"] == builds["arms"][arm]["sha256"], arm
        observed = ancestry_observations(ancestry)
        if control is None:
            control = observed
        if observed != control:
            for group, reference in control.items():
                keys = set(reference) | set(observed[group])
                changed = [key for key in sorted(keys) if observed[group].get(key) != reference.get(key)]
                if changed:
                    print(arm, group, changed, file=sys.stderr)
            raise SystemExit(f"{arm}: ancestry observation mismatch")
        observer_path = out / (arm + ".observer.json")
        observer = native([sys.executable, "-B", str(fixtures / "observer.py"), str(binary),
                           "--raw", str(out / (arm + ".observer.raw.json"))], fixtures, observer_path)
        if digest(observer_path) != FIXTURES["observer.expected.json"]:
            raise SystemExit(f"{arm}: observer output differs from the frozen receipt")
        summary[arm] = {
            "revision": builds["arms"][arm]["revision"],
            "binary_sha256": ancestry["binary"],
            "observer_sha256": digest(observer_path),
            "observer_accounting": observer["accounting"],
            "ancestry_sha256": digest(out / (arm + ".ancestry.json")),
            "ancestry_observations_sha256": hashlib.sha256(
                json.dumps(observed, sort_keys=True).encode()).hexdigest(),
            "planner_model": {
                group: {case: reading["planner"] for case, reading in ancestry[group]["observations"].items()
                        if "planner" in reading}
                for group in ("clean", "repair")
            },
        }
        print(arm, "matched both frozen fixture contracts", flush=True)
        (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

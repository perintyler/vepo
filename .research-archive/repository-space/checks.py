"""Trusted, fixed checks copied into the disposable fixture by pilot.py."""

import json
import sys
from pathlib import Path

DOMAINS = {
    "wire": ("v1", "v2", "legacy"),
    "producer": ("off", "on"),
    "consumer": ("off", "on"),
    "repair": ("off", "on"),
    "adapter": ("off", "on"),
    "telemetry": ("off", "on"),
}
PRIORITY = {"pass": 0, "unknown": 1, "fail": 2}
PREFIX = "space-checks "


def fact(name):
    path = Path("facts") / f"{name}.txt"
    text = path.read_text()
    for value in DOMAINS[name]:
        if text == f"state={value}\n":
            return value
    raise ValueError(f"unexpected fact in {path}: {text!r}")


def wire_compatibility():
    modern_wire = fact("wire") == "v2"
    batches = fact("producer") == "on"
    streaming = fact("consumer") == "on"
    repaired = fact("repair") == "on"
    return "fail" if modern_wire and batches and streaming and not repaired else "pass"


def adapter_requirement():
    wire, adapter = fact("wire"), fact("adapter")
    return "fail" if adapter == "on" and wire != "v2" else "pass"


def telemetry_feed():
    consumer, telemetry = fact("consumer"), fact("telemetry")
    return "unknown" if consumer == telemetry == "on" else "pass"


CHECKS = {
    "wire_compatibility": wire_compatibility,
    "adapter_requirement": adapter_requirement,
    "telemetry_feed": telemetry_feed,
}


def aggregate(verdicts):
    return max(verdicts, key=PRIORITY.__getitem__, default="pass")


def main(names):
    # The fixed verifier selects checks and never accepts changes from a Delta.
    results = {name: CHECKS[name]() for name in (names or CHECKS)}
    print(PREFIX + json.dumps(results, sort_keys=True))
    return {"pass": 0, "fail": 1, "unknown": 2}[aggregate(results.values())]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

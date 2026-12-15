#!/usr/bin/env python3
"""Build an offline dashboard from the checked-in parallel workflow runs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs/benchmarks/2026-12-14-scaling"


def load(file):
    return json.loads((ROOT / file).read_text())


def render():
    comparison = load("linux-16.json")
    rows = [load(f"probe-{count}.json") for count in (1, 2, 4, 8, 16)]
    for row in rows:
        if row["meta"]["fixture"] != comparison["meta"]["fixture"]:
            raise ValueError("Inconsistent fixture")
    data = json.dumps({"comparison": comparison, "probes": rows}).replace("<", r"\u003c")
    template = Path(__file__).with_name("scaling.html").read_text()
    (ROOT / "index.html").write_text(template.replace("/*DATA*/", data))


if __name__ == "__main__":
    render()

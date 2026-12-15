#!/usr/bin/env python3
"""Surface tests that nextest retried, from its JUnit report.

  report-flaky.py <junit.xml> [<list.txt>]

A test that failed and then passed on retry (FLAKY) does not fail the job, so it is listed
here instead: a warning annotation per test (shown on the run's summary page) and a table in
the job summary. A test that failed every attempt is listed too; the test step has already
failed the job for it. With <list.txt>, also writes one flaky test name per line there, for
the `CI result` job to collect. Exits 0 unless the report is unreadable.
"""

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

path = Path(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
if out:
    out.write_text("")
if not path.is_file():
    print(f"no JUnit report at {path} (the test step did not get as far as running tests)")
    sys.exit(0)

flaky, failed = [], []
for case in ET.parse(path).getroot().iter("testcase"):
    name = f"{case.get('classname')} {case.get('name')}"
    retried_ok = case.findall("flakyFailure") + case.findall("flakyError")
    if retried_ok:
        flaky.append((name, len(retried_ok), (retried_ok[0].get("message") or "").strip()))
    elif case.find("failure") is not None or case.find("error") is not None:
        failed.append(name)

runner = os.environ.get("RUNNER_OS", "")
lines = []
for name, n, msg in flaky:
    print(f"::warning title=Flaky test ({runner})::{name} failed {n}x, then passed on retry. {msg[:200]}")
    lines.append(f"| {name} | flaky: failed {n}x, passed on retry |")
for name in failed:
    lines.append(f"| {name} | failed every attempt |")

print(f"{len(flaky)} flaky, {len(failed)} failed")
if out:
    out.write_text("".join(f"{name}\n" for name, _, _ in flaky))
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        if lines:
            f.write(f"### Retried tests ({runner})\n\n| Test | Result |\n|---|---|\n" + "\n".join(lines) + "\n")
        else:
            f.write(f"### Retried tests ({runner})\n\nNo test needed a retry.\n")

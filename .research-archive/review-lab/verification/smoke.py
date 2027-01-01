"""Parallel writes must never share a private job directory."""

from pathlib import Path
import secrets, time


def run(binary, baseline, report):
    value = secrets.token_hex(12)
    with Path("same-file").open("x") as file:
        file.write(value)
    time.sleep(0.05)
    report("isolated", Path("same-file").read_text() == value, dict(marker=value))

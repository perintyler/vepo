"""Check a fixed two-row projection of the observed mixed native fixture."""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PHASES = ["baseline", "unrelated-tree", "restored", "case-blob", "restored"]
EXPECTED = {
    "baseline": (True, True),
    "unrelated-tree": (False, True),
    "case-blob": (True, False),
    "restored": (True, True),
}


def check(log):
    boards = re.findall(
        r"^draft-stage phase=([a-z-]+) reverse=(true|false) cold_parses=(\d+) warm_parses=(\d+) rows=(.+)$",
        log.read_text(),
        re.M,
    )
    assert [phase for phase, *_ in boards] == [p for p in PHASES for _ in range(2)]
    projections = []
    for i, (phase, reverse, cold, warm, rows) in enumerate(boards):
        assert (int(cold), int(warm)) == (1, int(i == 0))
        assert (reverse == "true") == bool(i % 2)
        labels = dict(row.rsplit("=", 1) for row in rows.split(","))
        assert len(labels) == 8
        original_owned = labels.get("0:owned+x", labels.get("0:owned"))
        pair = original_owned == "clean", labels["1:saved"] == "clean"
        assert pair == EXPECTED[phase]
        projections.append((phase, reverse, pair))
    return projections


local = check(HERE / "evidence/configured.log")
rented = check(HERE / "evidence/native-rented.log")
assert local == rented
for phase, left in EXPECTED.items():
    print(phase, *left)

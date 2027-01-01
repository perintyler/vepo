"""Constructed in-memory receipt migration. Run with Python 3.10+."""
import json
from decimal import Decimal

from planner import FAIL, PASS, UNKNOWN, plan

# Each change adds one independent setting. A reader can be upgraded before launch.
CHANGES = """
dual web
open web
dual app
dual core
open app
open mail
dual kiosk
dual mail
open kiosk
dual search
open search
dual pdf
open pdf
dual ledger
open replay
dual replay
open ledger
dual archive
open archive
dual audit
open audit
dual support
open support
dual export
open export
write cents
dual preview
open preview
dual refunds
open refunds
""".strip().splitlines()
TARGET = CHANGES.index("write cents") + 1
IDS = tuple(range(1, len(CHANGES) + 1))
OTHERS = tuple(i for i in IDS if i != TARGET)


def check(ids):
    """Send serialized receipts through every active reader. Return the first mismatch."""
    config = {CHANGES[i-1] for i in ids}
    readers = {"core"} | {s.split()[1] for s in config if s.startswith("open ")}
    for cents in (1234, 1, 0, -99):
        receipt = ({"cents": cents} if "write cents" in config
                   else {"usd": str(Decimal(cents) / 100)})
        wire = json.dumps(receipt)
        for name in sorted(readers):
            row = json.loads(wire)
            if "cents" in row and f"dual {name}" in config:
                actual = row["cents"]
            elif "usd" in row:
                actual = int(Decimal(row["usd"]) * 100)
            else:
                return f"{name} requires usd, received {wire}"
            if actual != cents:
                return f"{name} decoded {wire} as {actual}, expected {cents}"
    return ""


def rows():
    return ([check(OTHERS[:k]) for k in range(TARGET)],
            [check(OTHERS[:k] + (TARGET,)) for k in range(len(IDS))])


def grades(row):
    return [FAIL if error else PASS for error in row]


def verify(batches, expected_order, cap):
    """Independently replay the listed landings, including any customized order."""
    assert tuple(i for batch in batches for i in batch) == expected_order
    assert sorted(expected_order) == list(IDS) and (TARGET,) in batches
    applied = ()
    assert not check(applied)
    for batch in batches:
        assert 1 <= len(batch) <= cap
        applied += batch
        assert not check(applied), (applied, check(applied))


def show_order(batches):
    return " | ".join("+".join(f"{i:02}" for i in batch) for batch in batches)


def main():
    old, moved = rows()
    before, after = grades(old), grades(moved)
    print("Constructed receipt migration. k counts changes other than 26.")
    print("k   without 26   with 26")
    for k, error in enumerate(moved):
        previous = before[k] if k < len(before) else "-"
        print(f"{k:02}  {previous:12} {error or PASS}")
    for cap in (1, 2, 3):
        result = plan(before, after, TARGET, cap)
        k = result.positions[0]
        verify(result.batches, OTHERS[:k] + (TARGET,) + OTHERS[k:], cap)
        print(f"\nCap {cap}. Feasible k including unchanged 25 = {result.positions}")
        print("Verified earliest plan. Each | ends one landing.")
        print(show_order(result.batches))

    # Conceal one pass and ask how much earlier this missing evidence could let us go.
    after[8] = UNKNOWN
    print("\nWithhold the grade for k=8 with 26. Cap 2.")
    for label, assume in (("Proven", False), ("Optimistic", True)):
        result = plan(before, after, TARGET, 2, assume_missing=assume)
        print(f"{label} earliest k = {result.positions[0]}")

    # A manual restack changing one additional relative order.
    custom = [(1,), (2,), (3,), (4,), (26,), (5,), (7,), (6, 8)]
    custom += [(i,) for i in range(9, 15)] + [(15, 16)]
    custom += [(i,) for i in IDS if i > 16 and i != TARGET]
    order = (1, 2, 3, 4, 26, 5, 7, 6, 8) + OTHERS[8:]
    verify(custom, order, 2)
    print("\nRelax order. Swap 07 before 06. Verified cap 2 plan.")
    print(show_order(custom))


if __name__ == "__main__":
    main()

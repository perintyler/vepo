"""Constructed catalog import trial. Run with python3 -B proof.py."""
import csv
import io
from collections import Counter
from typing import NamedTuple


class Duty(NamedTuple):
    action: str
    consumers: tuple
    work: tuple
    sample: str
    expected: list


# Parent I-10, owned by Jo. Freeze these rows before editing child tickets.
MANUAL, PASTE, FILE = "I-11 manual", "I-12 paste", "I-13 upload"
owners = {MANUAL: "Jo", PASTE: "Rae", FILE: "Sam"}
parent = {
    "A": Duty("Keep literal commas", (MANUAL,), ("field entry",), "x,y", [["x,y"]]),
    "B": Duty("Read CRLF rows", (PASTE,), ("paste handler", "CSV reader"),
              "a\r\nb", [["a"], ["b"]]),
    "C": Duty("Decode UTF-8 BOM", (FILE,), ("byte decoder", "CSV reader"),
              "café", [["café"]]),
    "D": Duty("Keep quoted commas", (PASTE, FILE), ("CSV reader",),
              '"x,y",z', [["x,y", "z"]]),
    "E": Duty("Trim outer spaces", (MANUAL, PASTE, FILE), ("normalizer",),
              " a ", [["a"]]),
}
split = {MANUAL: ["A", "E"], PASTE: ["B"], FILE: ["C", "D"]}


def read_rows(route, text):
    if route == MANUAL:
        rows = [[text]]
    else:
        if route == FILE:
            raw = text.encode("utf-8-sig")
            text = raw.decode("utf-8-sig")
        rows = csv.reader(io.StringIO(text))
    return [[cell.strip() for cell in row] for row in rows]


def abandon(plan, dropped, duties):
    result = {t: ids.copy() for t, ids in plan.items() if t != dropped}
    for key in plan[dropped]:
        targets = [t for t in duties[key].consumers if t in result]
        if len(targets) > 1:
            raise ValueError(f"{key} needs a reviewer to select among {targets}")
        if targets:
            result[targets[0]].append(key)
    return result


def audit(plan, active, duties=parent, reader=read_rows):
    # active is set by the decision, independently of the proposed ticket edits.
    if set(plan) != active:
        raise ValueError("wrong tickets")
    claims = Counter(k for ids in plan.values() for k in ids)
    if claims.keys() - duties.keys():
        raise ValueError("unknown duty")
    evidence, needed = {}, set()
    for key, duty in duties.items():
        routes = [t for t in duty.consumers if t in active]
        if claims[key] != int(bool(routes)):
            raise ValueError(f"{key} expected {int(bool(routes))} assignment, got {claims[key]}")
        if not routes:
            continue
        ticket = next(t for t in plan if key in plan[t])
        if ticket not in routes or not owners.get(ticket):
            raise ValueError(f"{key} invalid owner")
        needed.update(duty.work)
        evidence[key] = []
        for route in routes:
            got = reader(route, duty.sample)
            if got != duty.expected:
                raise ValueError(f"{key} failed on {route}, observed {got!r}")
            evidence[key].append(f"{route} → `{got!r}`")
    return evidence, needed


def assignee(plan, key):
    for ticket, keys in plan.items():
        if key in keys:
            return f"{ticket} ({owners[ticket]})"
    return "Retired with upload"


def broken_paste(route, text):
    if route == PASTE:
        return [[c.strip() for c in line.split(",")] for line in text.splitlines()]
    return read_rows(route, text)


def main():
    live = {MANUAL, PASTE}
    before, prior = audit(split, set(owners))
    after = abandon(split, FILE, parent)
    evidence, keep = audit(after, live)
    print("# Constructed I-10 catalog import · replay\n")
    print("Jo owned A–E. Decision 1 split the parent. Decision 2 withdrew upload only.\n")
    print("Duty | Split | After withdrawal | Input | Observed after")
    print("---|---|---|---|---")
    for key, duty in parent.items():
        print(f"{key} {duty.action} | {assignee(split, key)} | {assignee(after, key)} "
              f"| `{duty.sample!r}` | {', '.join(evidence.get(key, [])) or '—'}")
    print("\nOriginal checks before withdrawal\n")
    for key, checks in before.items():
        print(f"* {key} {', '.join(checks)}")
    print("\nKeep", ", ".join(sorted(keep)))
    print("\nStop", ", ".join(sorted(prior - keep)))
    print("\n## Rejected edits\n")
    for label, plan, reader, reason in [
        ("Delete upload and all its duties", {t: split[t] for t in live}, read_rows, "D expected 1"),
        ("Copy E to paste too", {**after, PASTE: ["B", "D", "E"]}, read_rows, "E expected 1"),
        ("Keep obsolete C", {**after, PASTE: ["B", "D", "C"]}, read_rows, "C expected 0"),
        ("Reuse old proof after parser change", after, broken_paste, "D failed on I-12"),
    ]:
        try:
            audit(plan, live, reader=reader)
        except ValueError as error:
            if not str(error).startswith(reason):
                raise
            print(f"* {label} — {error}")
        else:
            raise AssertionError(label)

    # Counterexample. Remove a consumer from the source of truth itself.
    incomplete = {**parent, "D": parent["D"]._replace(consumers=(FILE,))}
    audit(split, set(owners), incomplete)
    proposal = abandon(split, FILE, incomplete)
    audit(proposal, live, incomplete, broken_paste)
    print("\n## False pass\n")
    print("Omit paste from D in the original inventory. Both audits pass. "
          f"D becomes {assignee(proposal, 'D').lower()}. "
          f"An independent paste probe returns `{broken_paste(PASTE, parent['D'].sample)!r}` "
          f"instead of `{parent['D'].expected!r}`.")


if __name__ == "__main__":
    main()

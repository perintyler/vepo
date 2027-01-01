"""Run tiny, constructed invoice contracts. No network or external programs."""

import json
from itertools import product
from pathlib import Path

from plan import OPTIONS

HERE = Path(__file__).resolve().parent


def emit(writer, amount):
    event = {}
    if writer in ("old", "dual"):
        event["total_cents"] = amount
    if writer in ("clean", "dual"):
        event["minor_units"] = amount
    return event


def read(reader, event):
    if reader == "old":
        return event["total_cents"]
    if reader == "strict":
        return event["minor_units"]
    return event["minor_units"] if "minor_units" in event else event["total_cents"]


def observe():
    for state in product(*[("old", *choices) for choices in OPTIONS]):
        writer, *readers = state
        events = [(amount, emit(writer, amount)) for amount in (0, 123, -19)]
        try:
            ok = all(read(r, event) == amount for amount, event in events for r in readers)
        except KeyError:
            ok = False
        yield state, "delivery/1", ok
        if "old" not in state:
            yield state, "wire/1", all("minor_units" in e for _, e in events)
            yield state, "wire/2", all(set(e) == {"minor_units"} for _, e in events)


if __name__ == "__main__":
    with (HERE / "observations.jsonl").open("w") as out:
        for state, check, ok in observe():
            print(json.dumps(dict(state=state, check=check,
                                  result="pass" if ok else "fail")), file=out)

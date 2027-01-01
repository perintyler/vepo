"""Record or retrieve trusted historical observations for Python excerpt packets."""
import argparse
import json
import sys
from pathlib import Path

from context_edit import _guards, _validate


def _context(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("supply a nonempty verification context")
    return value


def _targets(packet):
    # The focus selector uses name membership and returns spans in source order.
    return {path: sorted(set(names)) for path, names in packet["targets"].items()}


def record(packet, context, text):
    """Bind one reviewed observation to the complete source files and named roots."""
    fresh, _ = _validate(packet)
    if not isinstance(text, str) or not text.strip():
        raise ValueError("supply a nonempty observation")
    return {
        "format": "observation-v1",
        "origin": fresh["pin"],
        "targets": _targets(fresh),
        "guards": dict(fresh["guards"]),
        "context": _context(context),
        "text": text,
    }


def recall(packet, context, observations):
    """Keep historical observations separate from the editable packet and test results."""
    fresh, _ = _validate(packet)
    context = _context(context)
    targets = _targets(fresh)
    matched = []
    seen = set()
    checked = {fresh["pin"]}
    for row in observations:
        if not isinstance(row, dict) or row.get("format") != "observation-v1":
            raise ValueError("invalid observation format")
        if (row["context"] != context or row["targets"] != targets
                or row["guards"] != fresh["guards"]):
            continue
        # Recheck the originating files too. Never treat a copied guard as proof
        # that the origin had that content.
        if row["origin"] not in checked:
            if _guards(row["origin"], fresh["targets"]) != fresh["guards"]:
                raise ValueError("observation origin does not match recorded files")
            checked.add(row["origin"])
        if not isinstance(row["text"], str) or not row["text"].strip():
            raise ValueError("invalid observation text")
        item = {"origin": row["origin"], "text": row["text"]}
        key = (row["origin"], row["text"])
        if key not in seen:
            seen.add(key)
            matched.append(item)
    return {"pin": fresh["pin"], "context": context, "observations": matched}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("record", "recall"):
        cmd = commands.add_parser(name)
        cmd.add_argument("packet", type=Path)
        cmd.add_argument("context")
        if name == "recall":
            cmd.add_argument("observations", nargs="+", type=Path)
    args = parser.parse_args()
    packet = json.loads(args.packet.read_bytes())
    if args.command == "record":
        out = record(packet, args.context, sys.stdin.read())
    else:
        out = recall(packet, args.context, [json.loads(p.read_bytes()) for p in args.observations])
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Expose the named occurrence needed for an exact edit coordinate receipt."""
import argparse
import json
from pathlib import Path


def differences(before, after):
    if len(before) != len(after):
        return None
    return [offset for offset, (a, b) in enumerate(zip(before, after)) if a != b]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination", type=Path)
    args = ap.parse_args()
    original = b"package p\n//a\n//a\n"
    first = original[:12] + b"b" + original[13:]
    second = original[:16] + b"b" + original[17:]
    inserted = original[:10] + b"//a\n" + original[10:]
    sources = {"original": original, "first": first, "second": second, "inserted": inserted}
    result = {name: differences(original, text) for name, text in sources.items()}
    assert result == {"original": [], "first": [12], "second": [16], "inserted": None}
    assert len(second) == len(original) and second[12] == original[12] and second[16] != original[16]
    args.destination.mkdir()
    for name, data in sources.items():
        (args.destination / (name + ".go")).write_bytes(data)
    print(json.dumps(result))


if __name__ == "__main__":
    main()

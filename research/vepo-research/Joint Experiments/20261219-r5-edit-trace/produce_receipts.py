"""Build occurrence-bound changed coordinates from the pinned named-line plans."""
import argparse
from itertools import accumulate
import json
from pathlib import Path
import sys


def flatten(word):
    return b"".join(payload for _, payload in word)


def lfs(text):
    return [i for i, byte in enumerate(text) if byte == 10]


def build(modules):
    sys.path.insert(0, str(modules.resolve()))
    from line_order import END, Hunk
    from line_plan import compile_history

    header, left, right = (0, 1), (0, 2), (0, 3)
    line = b"var _ = 02\n"
    word = ((header, b"package p\n"), (left, line), (right, line))
    source = flatten(word)
    offsets = dict(zip((header, left, right, END), accumulate(
        (len(part) for _, part in word), initial=0), strict=True))
    offsets[END] = len(source)
    payloads = dict(word)

    def make(name, hunk):
        plan = compile_history([(7, [hunk])])
        assert plan is not None
        applied = plan.apply(word)
        assert applied is not None
        reordered = (word[0], word[2], word[1])
        assert flatten(reordered) == source
        assert plan.apply(reordered) is None
        ((old, new),) = plan.splices()
        old_payload = b"".join(payloads[token] for token in old[1:-1])
        new_payload = flatten(new)
        start = offsets[old[1]]
        end = offsets[old[-1]]
        child = flatten(applied)
        assert source[start:end] == old_payload
        assert source[:start] + new_payload + source[end:] == child
        if len(old_payload) != len(new_payload) or lfs(old_payload) != lfs(new_payload):
            changed = None
            assert len(source) != len(child) or lfs(source) != lfs(child)
        else:
            changed = [start + i for i, (a, b) in enumerate(
                zip(old_payload, new_payload, strict=True)) if a != b]
            assert changed == [i for i, (a, b) in enumerate(
                zip(source, child, strict=True)) if a != b]
        return {
            "case": name,
            "source": child.decode("ascii"),
            "coordinates": changed,
            "splice": {"start": start, "end": end, "old": old_payload.decode("ascii"),
                       "new": new_payload.decode("ascii"), "required": sorted(plan.required)},
            "same_bytes_reordered_names_refused": True,
        }

    cases = [
        make("first-compatible", Hunk((header, left, right), 1, 2, (b"var _ = 07\n",))),
        make("first-rejected", Hunk((header, left, right), 1, 2, (b"var _ = 08\n",))),
        make("second-rejected", Hunk((left, right, END), 1, 2, (b"var _ = 08\n",))),
        make("inserted", Hunk((left, right), 1, 1, (line,))),
    ]
    assert [case["coordinates"] for case in cases] == [[19], [19], [30], None]
    return {"base": source.decode("ascii"), "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", type=Path)
    result = build(parser.parse_args().modules)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

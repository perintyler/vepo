"""Choose cuts for the actual compact JSON encoding of excerpt arrays."""
import json

from windows import render, windows


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def compact(source, spans):
    """Minimize encoded bytes, then the number of excerpts."""
    pieces = render(source, windows(source, spans, 0))
    if not pieces:
        return ()
    out = []
    start, end, _ = pieces[0]
    for following, stop, _ in pieces[1:]:
        # A split pays two interior indices, punctuation and string delimiters.
        # The external indices and required text cancel. Costs are per gap.
        split = len(encode([0, end, ""])) + 1 + len(encode([following, 0, ""]))
        joined = len(encode([0, 0, source[end:following]]))
        if split < joined:
            out.append((start, end, source[start:end]))
            start = following
        end = stop
    out.append((start, end, source[start:end]))
    return tuple(out)

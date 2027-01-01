from itertools import accumulate


def windows(source, spans, overhead):
    """Return the lowest-cost whole-line windows covering the requested spans."""
    if not spans:
        return ()

    byte_offsets = tuple(accumulate(
        (len(line.encode("utf-8")) for line in source.splitlines(keepends=True)),
        initial=0,
    ))
    ordered_spans = iter(sorted(spans))
    first, last = next(ordered_spans)
    result = []
    for next_first, next_last in ordered_spans:
        if next_first > last + 1:
            gap_bytes = byte_offsets[next_first - 1] - byte_offsets[last]
            # Joining pays for the gap and saves one window's overhead.
            if gap_bytes > overhead:
                result.append((first, last))
                first = next_first
        last = max(last, next_last)
    result.append((first, last))
    return tuple(result)


def render(source, windows):
    """Return character offsets and exact source slices for the windows."""
    if not windows:
        return ()

    char_offsets = tuple(accumulate(
        map(len, source.splitlines(keepends=True)), initial=0,
    ))
    result = []
    for first, last in windows:
        start = char_offsets[first - 1]
        end = char_offsets[last]
        result.append((start, end, source[start:end]))
    return tuple(result)

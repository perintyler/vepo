from itertools import accumulate


def windows(source, spans, overhead):
    if not spans:
        return ()
    offsets = list(accumulate(
        (len(line.encode("utf-8")) for line in source.splitlines(keepends=True)),
        initial=0,
    ))
    ordered = iter(sorted(spans))
    start, end = next(ordered)
    result = []
    for first, last in ordered:
        if first > end + 1 and offsets[first - 1] - offsets[end] > overhead:
            result.append((start, end))
            start, end = first, last
        else:
            end = max(end, last)
    result.append((start, end))
    return tuple(result)


def render(source, windows):
    if not windows:
        return ()
    offsets = list(accumulate(map(len, source.splitlines(keepends=True)), initial=0))
    result = []
    for first, last in windows:
        start, end = offsets[first - 1], offsets[last]
        result.append((start, end, source[start:end]))
    return tuple(result)

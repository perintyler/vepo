from __future__ import annotations


def windows(source, spans, overhead):
    """Return minimum-cost whole-line windows covering the requested spans."""
    lines = source.splitlines(keepends=True)
    if not spans:
        return ()

    required = sorted(spans)
    merged = []
    for first, last in required:
        if merged and first <= merged[-1][1] + 1:
            if last > merged[-1][1]:
                merged[-1] = (merged[-1][0], last)
        else:
            merged.append((first, last))

    sizes = [len(line.encode("utf-8")) for line in lines]
    prefix = [0]
    for size in sizes:
        prefix.append(prefix[-1] + size)

    result = []
    first, last = merged[0]
    for next_first, next_last in merged[1:]:
        gap_bytes = prefix[next_first - 1] - prefix[last]
        if gap_bytes <= overhead:
            last = next_last
        else:
            result.append((first, last))
            first, last = next_first, next_last
    result.append((first, last))
    return tuple(result)


def render(source, windows):
    """Render 1-based inclusive line windows as exact text and char offsets."""
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    return tuple(
        (offsets[first - 1], offsets[last], "".join(lines[first - 1:last]))
        for first, last in windows
    )

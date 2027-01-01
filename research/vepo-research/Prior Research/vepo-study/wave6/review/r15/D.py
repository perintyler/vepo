"""Exact anchor placement and span translation helpers."""


def locate(text, anchors):
    """Return the unique ordered, non-overlapping placement of anchors."""
    if not anchors:
        return ()
    n = len(text)
    earliest = []
    cursor = 0
    for anchor in anchors:
        if not anchor:
            raise ValueError("anchors must be nonempty")
        pos = text.find(anchor, cursor)
        if pos < 0:
            raise ValueError("anchors cannot be placed")
        earliest.append(pos)
        cursor = pos + len(anchor)

    latest = [0] * len(anchors)
    cursor = n
    for i in range(len(anchors) - 1, -1, -1):
        anchor = anchors[i]
        pos = text.rfind(anchor, 0, cursor)
        if pos < 0:
            raise ValueError("anchors cannot be placed")
        latest[i] = pos
        cursor = pos

    if earliest != latest:
        raise ValueError("anchor placement is ambiguous")
    return tuple(earliest)


def translate(old, current, spans):
    """Relocate sorted disjoint ranges by uniquely locating their old text."""
    anchors = []
    previous_end = 0
    old_length = len(old)
    for span in spans:
        if not isinstance(span, tuple) or len(span) != 2:
            raise ValueError("each span must be a pair")
        start, end = span
        if (isinstance(start, bool) or not isinstance(start, int)
                or isinstance(end, bool) or not isinstance(end, int)):
            raise ValueError("span indices must be integers")
        if start < 0 or end > old_length or start >= end or start < previous_end:
            raise ValueError("spans must be nonempty, sorted, disjoint, and in bounds")
        anchors.append(old[start:end])
        previous_end = end

    starts = locate(current, anchors)
    return tuple((start, start + len(anchor))
                 for start, anchor in zip(starts, anchors))

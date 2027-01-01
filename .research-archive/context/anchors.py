def locate(text, anchors):
    earliest = []
    cursor = 0
    for anchor in anchors:
        if not anchor:
            raise ValueError("Empty anchor")
        position = text.find(anchor, cursor)
        if position < 0:
            raise ValueError("No placement")
        earliest.append(position)
        cursor = position + len(anchor)

    if not earliest:
        return ()

    # Greedy searches from either end give the coordinatewise placement bounds.
    # Search reversed strings to use forward substring matching in both passes.
    length = len(text)
    reversed_text = text[::-1]
    cursor = 0
    for anchor, first in zip(reversed(anchors), reversed(earliest)):
        cursor = reversed_text.find(anchor[::-1], cursor) + len(anchor)
        if length - cursor != first:
            raise ValueError("Ambiguous placement")
    return tuple(earliest)


def translate(old, current, spans):
    anchors = []
    cursor = 0
    for span in spans:
        try:
            start, end = span
        except (TypeError, ValueError):
            raise ValueError(f"Invalid range: {span!r}") from None
        if (
            not isinstance(start, int)
            or isinstance(start, bool)
            or not isinstance(end, int)
            or isinstance(end, bool)
            or not cursor <= start < end <= len(old)
        ):
            raise ValueError(f"Invalid range: {span!r}")
        anchors.append(old[start:end])
        cursor = end
    return tuple(
        (start, start + len(anchor))
        for start, anchor in zip(locate(current, anchors), anchors)
    )

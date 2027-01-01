def locate(text, anchors):
    """Return the starts of the unique ordered, non-overlapping placement."""
    earliest = []
    end = 0
    for anchor in anchors:
        if not anchor:
            raise ValueError("anchors must be nonempty")
        start = text.find(anchor, end)
        if start < 0:
            raise ValueError("anchors have no ordered placement")
        earliest.append(start)
        end = start + len(anchor)

    # The forward and backward greedy passes give the minimum and maximum
    # possible start of each anchor. They agree exactly for a unique placement.
    start = len(text)
    for anchor, first_start in zip(reversed(anchors), reversed(earliest)):
        start = text.rfind(anchor, 0, start)
        if start != first_start:
            raise ValueError("anchors have multiple ordered placements")
    return tuple(earliest)


def translate(old, current, spans):
    """Relocate the slices of old as a unique ordered placement in current."""
    previous_end = 0
    anchors = []
    for span in spans:
        try:
            start, end = span
        except (TypeError, ValueError) as error:
            raise ValueError("each span must be a pair of indices") from error
        if (
            not isinstance(start, int)
            or not isinstance(end, int)
            or isinstance(start, bool)
            or isinstance(end, bool)
            or not previous_end <= start < end <= len(old)
        ):
            raise ValueError("spans must be nonempty, ordered and disjoint within old")
        anchors.append(old[start:end])
        previous_end = end

    starts = locate(current, anchors)
    return tuple((start, start + len(anchor)) for start, anchor in zip(starts, anchors))

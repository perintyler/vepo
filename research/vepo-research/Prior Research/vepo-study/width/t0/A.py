def frontier(rows):
    """Return the indices of rows without a strict dominator."""
    complete = [
        (index, row) for index, row in enumerate(rows) if None not in row
    ]
    dominated = set()
    for index, row in complete:
        for _, candidate in complete:
            if candidate != row and all(
                left <= right for left, right in zip(candidate, row)
            ):
                dominated.add(index)
                break
    return [index for index in range(len(rows)) if index not in dominated]

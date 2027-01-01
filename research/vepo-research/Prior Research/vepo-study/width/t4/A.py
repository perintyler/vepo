def frontier(rows):
    """Return the indices of rows that no complete row dominates."""
    complete = [row for row in rows if None not in row]
    return [
        index
        for index, row in enumerate(rows)
        if None in row or not any(
            other != row and all(left <= right for left, right in zip(other, row))
            for other in complete
        )
    ]

def frontier(rows):
    complete = [row for row in rows if all(cost is not None for cost in row)]
    return [
        index
        for index, row in enumerate(rows)
        if any(cost is None for cost in row)
        or not any(
            other != row and all(a <= b for a, b in zip(other, row))
            for other in complete
        )
    ]

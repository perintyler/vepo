"""Small exhaustive reference oracle for Vepo Search Lab validation.

Masks are integer bitsets. A result is certified only when its own row is
unambiguously failing and every strict subset has an unambiguously passing
row. Missing, malformed, unknown, or internally disagreeing rows are
inconclusive and prevent certification.
"""


def _verdict(values):
    """Return pass/fail only for unanimous recognized observations."""
    if isinstance(values, str):
        values = [values]
    try:
        normalized = {str(value).strip().lower() for value in values}
    except TypeError:
        return None
    if normalized == {"pass"}:
        return "pass"
    if normalized == {"fail"}:
        return "fail"
    return None


def oracle(n, observations):
    """Return inclusion-minimal failing masks certified by all strict subsets.

    `observations` maps masks to iterable labels (`pass`, `fail`, `unknown`,
    or `conflict`). No inference is made for unobserved masks. The exhaustive
    subset check deliberately requires every strict subset, including mask 0.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    rows = {}
    for mask, values in observations.items():
        if not isinstance(mask, int) or mask < 0 or mask >= (1 << n):
            continue
        rows[mask] = _verdict(values)

    certified = []
    for mask in range(1 << n):
        if rows.get(mask) != "fail":
            continue
        subset = (mask - 1) & mask
        all_pass = True
        while True:
            if rows.get(subset) != "pass":
                all_pass = False
                break
            if subset == 0:
                break
            subset = (subset - 1) & mask
        if all_pass:
            certified.append(mask)
    return sorted(certified)


def cases():
    """Yield adversarial and diagnostic (name, n, observations) test tables."""
    yield ("single cause", 2, {0: ["pass"], 1: ["fail"], 2: ["pass"], 3: ["fail"]})
    yield (
        "independent causes",
        3,
        {
            0: ["pass"],
            1: ["fail"],
            2: ["pass"],
            3: ["fail"],
            4: ["fail"],
            5: ["fail"],
            6: ["fail"],
            7: ["fail"],
        },
    )
    # A failing superset is masked by one failing strict subset.
    yield (
        "masking",
        3,
        {
            0: ["pass"],
            1: ["fail"],
            2: ["pass"],
            3: ["fail"],
            4: ["pass"],
            5: ["fail"],
            6: ["pass"],
            7: ["fail"],
        },
    )
    yield (
        "flaky rows",
        2,
        {0: ["pass"], 1: ["fail", "pass"], 2: ["pass"], 3: ["fail"]},
    )
    yield ("incomplete subset lattice", 2, {0: ["pass"], 1: ["pass"], 3: ["fail"]})
    yield (
        "explicit conflict",
        2,
        {0: ["pass"], 1: ["pass", "fail"], 2: ["pass"], 3: ["fail"]},
    )
    # Neither singleton fails; only their interaction does.
    yield ("pair interaction", 2, {0: ["pass"], 1: ["pass"], 2: ["pass"], 3: ["fail"]})
    # Three-way interaction alongside a separate cause.
    yield (
        "higher interaction",
        4,
        {
            0: ["pass"],
            1: ["fail"],
            2: ["pass"],
            3: ["fail"],
            4: ["pass"],
            5: ["pass"],
            6: ["pass"],
            7: ["fail"],
            8: ["pass"],
            9: ["pass"],
            10: ["pass"],
            11: ["fail"],
            12: ["pass"],
            13: ["fail"],
            14: ["pass"],
            15: ["fail"],
        },
    )


if __name__ == "__main__":
    expected = {
        "single cause": [1],
        "independent causes": [1, 4],
        "masking": [1],
        "flaky rows": [],
        "incomplete subset lattice": [],
        "explicit conflict": [],
        "pair interaction": [3],
        "higher interaction": [1],
    }
    for name, n, observations in cases():
        result = oracle(n, observations)
        assert result == expected[name], (name, result, expected[name])
    assert oracle(0, {0: ["fail"]}) == []
    assert oracle(0, {0: ["pass"]}) == []
    assert oracle(2, {0: ["pass"], 1: ["fail"], 2: ["fail"], 3: ["fail"]}) == [1, 2]
    print("independent oracle: all 11 checks passed")

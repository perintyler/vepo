def oracle(h, k, t, charge):
    """Minimum cell count for 1 <= k <= t <= h <= 9."""
    for m in range(k, h + 1):
        found = False

        # Enumerate each multiset of m positive group sizes summing to h
        # exactly once, in nondecreasing lexicographic order.
        def visit(prefix, remaining, lower):
            nonlocal found
            if found:
                return
            slots = m - len(prefix)
            if slots == 0:
                if remaining != 0:
                    return
                charge(1)  # One complete integer partition examined.
                if sum(prefix[-k:]) <= t:
                    found = True
                return

            # Leave at least `lower` tasks for each remaining group.
            for size in range(lower, remaining // slots + 1):
                visit(prefix + (size,), remaining - size, size)

        visit((), h, 1)
        if found:
            return m

    raise ValueError("no feasible partition")


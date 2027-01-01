"""Check an order and lower-bound certificate given endpoint read masks."""

from products import bits


def require(ok):
    if not ok:
        raise ValueError("invalid migration certificate")


def masks(paths, old, new):
    limit = 1 << len(paths)
    require(len(set(paths)) == len(paths) and len(old) == len(new))
    for a, b in zip(old, new):
        require(0 <= a < limit and 0 <= b < limit and (a & b or a == b == 0))


def verify(paths, old, new, plan, charge):
    """Use path names for the order, bit masks for the core and root indices for pairs."""
    masks(paths, old, new)
    order = plan["order"]
    require(len(order) == len(paths) and set(order) == set(paths))
    require(type(plan["lower"]) is int and type(plan["upper"]) is int)
    require(0 <= plan["lower"] <= plan["upper"] <= len(old))
    require(len(plan["misses"]) == len(paths)+1)
    require(all(type(v) is int for v in plan["misses"]))

    pos = {p: 1 << i for i, p in enumerate(paths)}
    selected = 0
    peak_mask = peak = 0
    for k in range(len(paths)+1):
        if k:
            selected |= pos[order[k-1]]
        charge("prefix_checks", len(old))
        misses = sum(bool(a & selected and b & ~selected) for a, b in zip(old, new))
        require(misses == plan["misses"][k])
        if misses > peak:
            peak_mask, peak = selected, misses
    require(peak == plan["upper"])

    core = plan["core"]
    require(type(core) is int and 0 <= core < 1 << len(paths))
    pairs = plan["pairs"]
    require(set(pairs) <= {str(b.bit_length()) for b in bits(core)})
    if not core:
        require(plan["lower"] == 0)
    for last in bits(core):
        forced = core ^ last
        charge("lower_checks", len(old))
        used = {i for i, (a, b) in enumerate(zip(old, new)) if a & forced and b & last}
        bound = len(used)
        for i, j in pairs.get(str(last.bit_length()), []):
            charge("lower_checks", 1)
            require(type(i) is int and type(j) is int and 0 <= i < len(old) and 0 <= j < len(old))
            require(i != j and i not in used and j not in used)
            require(old[i] & forced and new[j] & last and new[i] & old[j] & ~core)
            used.update((i, j))
            bound += 1
        require(bound >= plan["lower"])
    return peak_mask

def prepare(n, factors):
    """Group each factor at its last bit and compute the live bits per layer."""
    closing = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if not scope:
            if table != "P":
                return None
            continue
        last = max(scope)
        closing[last].append((scope, table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], last)

    expires = [0] * n
    for bit, last in enumerate(last_use):
        expires[last] |= 1 << bit

    layers = []
    keep = 0
    for bit, checks in enumerate(closing):
        bit_mask = 1 << bit
        keep = (keep | bit_mask) & ~expires[bit]
        layers.append((bit_mask, keep, checks))
    return layers


def extend(state, layer):
    """Yield a chosen bit and the next state for each passing extension."""
    bit_mask, keep, checks = layer
    for chosen in (0, 1):
        assignment = state | (bit_mask if chosen else 0)
        for scope, table in checks:
            index = sum(
                ((assignment >> bit) & 1) << offset
                for offset, bit in enumerate(scope)
            )
            if table[index] != "P":
                break
        else:
            yield chosen, assignment & keep

from helper_w3a9 import build_layers


def solve(n, factors, weights, origin):
    layers = build_layers(n, factors)
    if layers is None or origin < 0:
        return None

    prefix_counts = [{0: 1}]
    for transitions in layers:
        counts = {}
        for state, choices in transitions.items():
            count = prefix_counts[-1][state]
            for successor in choices:
                if successor is not None:
                    counts[successor] = counts.get(successor, 0) + count
        prefix_counts.append(counts)

    if origin >= prefix_counts[-1][0]:
        return None

    rank = origin
    mask = 0
    # Follow the selected suffix backwards so the largest bit decides first.
    allowed = {0}
    for index in range(n - 1, -1, -1):
        zero_states = set()
        one_states = set()
        zero_count = 0
        for state, (zero, one) in layers[index].items():
            if zero in allowed:
                zero_states.add(state)
                zero_count += prefix_counts[index][state]
            if one in allowed:
                one_states.add(state)
        if rank < zero_count:
            allowed = zero_states
        else:
            allowed = one_states
            rank -= zero_count
            mask |= 1 << index
    return mask

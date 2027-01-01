from helper_w3a9 import build_layers


def solve(n, factors, weights, origin):
    layers = build_layers(n, factors)
    result = [None] * n
    if layers is None:
        return tuple(result)

    prefixes = [{0: 0}]
    for index, transitions in enumerate(layers):
        utility = {}
        for state, choices in transitions.items():
            prefix = prefixes[-1][state]
            for bit, successor in enumerate(choices):
                if successor is None:
                    continue
                candidate = prefix + (weights[index] if bit else 0)
                previous = utility.get(successor)
                if previous is None or candidate > previous:
                    utility[successor] = candidate
        prefixes.append(utility)

    suffixes = {0: 0}
    for index in range(n - 1, -1, -1):
        utility = {}
        origin_bit = (origin >> index) & 1
        for state, choices in layers[index].items():
            for bit, successor in enumerate(choices):
                if successor not in suffixes:
                    continue
                suffix = suffixes[successor] + (weights[index] if bit else 0)
                previous = utility.get(state)
                if previous is None or suffix > previous:
                    utility[state] = suffix
                if bit != origin_bit:
                    candidate = prefixes[index][state] + suffix
                    if result[index] is None or candidate > result[index]:
                        result[index] = candidate
        suffixes = utility
    return tuple(result)

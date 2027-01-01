from helper_w3a8 import passing_transitions


def solve(n, factors, weights, origin):
    layers = passing_transitions(n, factors)
    counts = [[0] * n for _ in range(n)]
    if layers is None:
        return tuple(map(tuple, counts))

    suffix = [{} for _ in range(n + 1)]
    suffix[n] = {0: 1}
    for i in range(n - 1, -1, -1):
        following = suffix[i + 1]
        suffix[i] = {
            state: following.get(skip, 0) + following.get(take, 0)
            for state, (skip, take) in layers[i].items()
        }

    prefixes = {0: (1, [])}
    for i, layer in enumerate(layers):
        updated = {}
        for state, (total, selecting) in prefixes.items():
            for value, target in enumerate(layer[state]):
                completions = suffix[i + 1].get(target, 0)
                if not completions:
                    continue
                target_total, target_selecting = updated.get(target, (0, None))
                if target_selecting is None:
                    target_selecting = [0] * (i + 1)
                updated[target] = (target_total + total, target_selecting)
                for j, selected in enumerate(selecting):
                    target_selecting[j] += selected
                if value:
                    target_selecting[i] += total
                    counts[i][i] += total * completions
                    for j, selected in enumerate(selecting):
                        joint = selected * completions
                        counts[i][j] += joint
                        counts[j][i] += joint
        prefixes = updated
    return tuple(map(tuple, counts))

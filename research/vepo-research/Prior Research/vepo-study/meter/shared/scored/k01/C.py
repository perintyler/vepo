from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    rank = {'P': 0, 'U': 1, 'F': 2}
    # Each entry is (Hamming distance, utility, mask), grouped by severity.
    dp = {0: {rank[initial]: (0, 0, 0)}}
    for bit, edges in enumerate(graph):
        nxt = {}
        origin_bit = (origin >> bit) & 1
        for src, dst, chosen, local in edges:
            states = dp.get(src)
            if states is None:
                continue
            add_dist = int(chosen != origin_bit)
            add_utility = weights[bit] if chosen else 0
            add_mask = (1 << bit) if chosen else 0
            for severity, (distance, utility, mask) in states.items():
                new_severity = max(severity, rank[local])
                candidate = (distance + add_dist, utility + add_utility,
                             mask | add_mask)
                dest_states = nxt.setdefault(dst, {})
                old = dest_states.get(new_severity)
                if old is None or (candidate[0], -candidate[1], candidate[2]) < (
                        old[0], -old[1], old[2]):
                    dest_states[new_severity] = candidate
        dp = nxt
    result = dp.get(0, {}).get(rank['P'])
    return None if result is None else result[2]

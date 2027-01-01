def explain(n, signals, rules, mask):
    # Verdict counts let each selected bit replace only the rule rows that
    # mention it, while retaining all unaffected rows in constant time.
    counts = [0, 0, 0]  # P, U, F
    changes = [[0, 0, 0, 0, 0, 0] for _ in range(n)]
    verdict_code = {'P': 0, 'U': 1, 'F': 2}

    for scope, table in rules:
        index = 0
        selected_positions = []
        for pos, bit in enumerate(scope):
            if mask >> bit & 1:
                index |= 1 << pos
                selected_positions.append((bit, 1 << pos))
        old = verdict_code[table[index]]
        counts[old] += 1
        for bit, unit in selected_positions:
            new = verdict_code[table[index - unit]]
            row = changes[bit]
            row[old] -= 1
            row[new] += 1

    def verdict_from(c):
        if c[2]:
            return 'F'
        if c[1]:
            return 'U'
        return 'P'

    original_verdict = verdict_from(counts)
    total_cost = total_value = 0
    saved = [0] * n
    lost = [0] * n
    for scope, cost, value in signals:
        sole = -1
        number = 0
        for bit in scope:
            if mask >> bit & 1:
                sole = bit
                number += 1
                if number > 1:
                    break
        if number:
            total_cost += cost
            total_value += value
            if number == 1:
                saved[sole] += cost
                lost[sole] += value

    result = [None] * n
    for bit in range(n):
        if mask >> bit & 1:
            delta = changes[bit]
            after_counts = [counts[k] + delta[2*k] + delta[2*k+1]
                            for k in range(3)]
            # delta stores per-verdict old removal then new addition.
            after_counts = [counts[k] + delta[2*k] + delta[2*k+1]
                            for k in range(3)]
            result[bit] = (verdict_from(after_counts), saved[bit], lost[bit])
    return original_verdict, total_cost, total_value, tuple(result)

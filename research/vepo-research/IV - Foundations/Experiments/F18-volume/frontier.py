"""Deadlines and total requested paths when at most one path is lost."""
from bisect import bisect_left


def tables(steps, budget):
    # Z and A as in the proof. Monotone pointer for each DP row.
    z = [[1] * (budget + 1)]
    a = []
    for _ in range(steps):
        row = []
        take = 0
        for b in range(budget + 1):
            while take < b and take + 1 <= z[-1][b - take - 1]:
                take += 1
            row.append(take)
        a.append(row)
        z.append([x + y for x, y in zip(z[-1], row)])
    return z, a


def plan(n, deadline):
    if type(n) is not int or type(deadline) is not int or n < 1 or deadline < 1:
        raise ValueError
    if deadline < 1 + (n - 1).bit_length():
        raise ValueError("deadline infeasible")
    deadline = min(deadline, n)
    z, a = tables(deadline - 1, n)
    b = max(1, bisect_left(z[-1], n))
    return n - 1 + b, (n, deadline, b, a)


def recover(program, observe):
    n, deadline, b, a = program
    labels = {}

    def test(keys):
        if not keys:
            return False
        receipt = observe(keys)
        if receipt is None:
            return True
        if not isinstance(receipt, dict) or set(receipt) != set(keys):
            raise ValueError("incomplete receipt")
        labels.update(receipt)
        return False

    unseen = tuple(range(n))
    for r in reversed(range(deadline-1)):
        group = unseen[:a[r][b]]
        unseen = unseen[len(group):]
        if not test(group):
            continue
        b -= len(group)
        options = group
        for i in reversed(range(r)):
            if len(options) == 1:
                break
            size = min(len(options) - 1, a[i][b])
            if test(options[:size]):
                b -= size
                options = options[:size]
            else:
                options = options[size:]
        if len(options) != 1:
            raise ValueError("unresolved erasures")
        lost, = options
        remaining = tuple(i for i in range(n) if i != lost and i not in labels)
        if test(remaining):
            raise ValueError("additional erasure")
        return lost, labels
    if len(unseen) > 1:
        raise ValueError("unresolved clean branch")
    return (unseen[0] if test(unseen) else None), labels

"""Test two- and three-coordinate costs with absence and lexical ties."""
from itertools import product


def pick(rows,weights):
    return min((sum(a*b for a,b in zip(row,weights)),i) for i,row in rows.items())[1]


for width in (2,3):
    stable = changed = skipped = 0
    for a,b in product(product((0,1,2,None),repeat=width),repeat=2):
        rows = {i: row for i,row in enumerate((a,b)) if None not in row}
        if not rows:
            skipped += 1
            continue
        c = pick(rows,[1]*width)
        witnesses = [(i,r) for r in rows for i in range(width) if rows[r][i]<rows[c][i]]
        if witnesses:
            changed += 1
            for i,r in witnesses:
                weights = [1]*width
                weights[i] += 1+sum(rows[r])
                assert pick(rows,weights) != c
        else:
            stable += 1
            for weights in product((1,2,8),repeat=width):
                assert pick(rows,weights) == c
    print(width,stable,"stable,",changed,"reversed,",skipped,"absent")

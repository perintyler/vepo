from itertools import permutations,combinations
orders=list(permutations(range(6)))
for i,j in combinations(orders[1:],2):
    rows=orders[0],i,j
    hits={tuple(next(x for x in w if x in z) for w in rows) for z in combinations(range(6),3)}
    if len(hits)==20:
        print(rows)
        break

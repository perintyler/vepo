from itertools import product,combinations
full=set(range(6))
R=[set(c) for c in combinations(full,3) if 0 in c]
for mask in product(range(2),repeat=10):
    chosen=[a if b else full-a for a,b in zip(R,mask)]
    if all(sum(i in a for a in chosen)==5 for i in full):
        print([''.join(map(str,sorted(a))) for a in chosen])
        break
else: print('none')

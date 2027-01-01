from unary import closure,binary
from itertools import product,combinations
from collections import Counter
C=Counter()
for sizes in [[2,2,2],[2,2,3]]:
    all_x=list(product(*(range(n) for n in sizes)))
    for mask in range(1,1<<len(all_x)):
        W=[x for i,x in enumerate(all_x) if mask>>i&1]
        S=set(W)
        def choose(scores):
            return max(W,key=lambda x:sum(row[a] for row,a in zip(scores,x)))
        isclosed=all(tuple(map(op,x,y)) in S for x,y in product(W,repeat=2) for op in (min,max))
        pairs={(i,j):{(x[i],x[j]) for x in W} for i,j in combinations(range(3),2)}
        pairhull={x for x in all_x if all((x[i],x[j]) in d for (i,j),d in pairs.items())}
        if isclosed:
            calls,ok=closure(sizes,choose)
            assert {x for x in all_x if ok(x)}==S
            assert calls<=sum(sizes)-2
            C.update(closed=1)
        calls,ok=binary(sizes,choose)
        assert {x for x in all_x if ok(x)}==pairhull
        C.update(networks=S==pairhull,sets=1)
print(C)

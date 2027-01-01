from itertools import product,permutations
from math import prod,exp,sqrt,factorial
from functools import reduce
from operator import xor
ops=0
def step():
    global ops
    assert ops<180000
    ops+=1
for Q,k in [((1,2,3,4),2),((1,2,4,7),3),((1,2,4,8),4)]:
    words=range(1<<max(Q).bit_length())
    weights={v:(i+1)/61 for i,v in enumerate(Q+(-1,-2,-3,-4,-5,-6))}
    weights[-1]+=1-sum(weights.values())
    q=sum(weights[i] for i in Q)
    a=max(weights.values())
    for p in (3,4,5):
        h=k//2
        total=mean=0
        assert p*a<1
        for tup in permutations(weights,p):
            step()
            w=1
            left=1
            for i in tup:
                w*=weights[i]/left
                left-=weights[i]
            raw=sum(prod(1.5-((x&i).bit_count()%2) for i in tup if i in Q) for x in words)/len(words)
            total+=w
            mean+=w*abs(raw-1)
        rhs=(a/q)**(h/2)*sqrt(factorial(h))*exp(p*q/(2*(1-p*a)))
        assert abs(total-1)<1e-10 and mean<=rhs
        print(k,p,round(mean,8),ops)

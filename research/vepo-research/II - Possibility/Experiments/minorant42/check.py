from bound import *
from closure import Work
from tiny_oracle import distance
import random
rng=random.Random(4201)
def word(n):
    return [rng.randrange(3) for i in range(rng.randrange(n+1))]
budget=Budget()
work=Work()
events=Counter()
for i in range(120):
    n=2+i%6
    sites=[(1<<j,[word(3),word(3)]) for j in range(n)]
    t=word(10)
    rules=[]
    for _ in range(rng.randrange(1,n+2)):
        a,b=rng.sample(range(1,n+1),2)
        rules.append((-a,b))
    used=sum({1<<(abs(i)-1) for c in rules for i in c})
    vals=[]
    for k in range(1<<n):
        seq=[c for bit,words in sites for c in words[bool(k&bit)]]
        vals.append(distance(seq,t,events))
    allowed=[k for k in range(1<<n) if all(not k&(1<<(-a-1)) or k&(1<<(b-1)) for a,b in rules)]
    opt=min(vals[k] for k in allowed)
    for qs,z in [(sites,t),(reverse(sites),t[::-1])]:
        costs={}
        pivot=sweep(qs,z,used,costs,budget)
        assert pivot==min(vals)
        for k,v in enumerate(vals):
            assert v>=pivot+sum(c[bool(bit&k)] for bit,c in costs.items())
        lb,k=optimize(n,rules,costs,pivot,work)
        ub,u=recover(sites,t,used,k,budget)
        assert k|u in allowed and vals[k|u]==ub and lb<=opt<=ub
        events.update(dict(gap=int(lb<opt),miss=int(ub>opt),proven=int(lb==ub)))
print(events,budget,work)

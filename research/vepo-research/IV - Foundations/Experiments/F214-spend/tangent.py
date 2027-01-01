from math import comb
from itertools import combinations
ops=0
def step():
    global ops
    assert ops<200000
    ops+=1
def B(t):return comb(t,2)
def value(t):return B(n)-B(n-t)
miss=uncertain=exact=count=0
for k in range(3,6):
    U=list(combinations(range(k),2))
    for graph in range(1,1<<len(U)):
        E=[e for i,e in enumerate(U) if graph>>i&1]
        n=len(E)+1
        data=[]
        for S in range(1<<k):
            step()
            t=sum(1 for u,v in E if S>>u&S>>v&1)
            data.append((t,S.bit_count()))
        for p in range(1,1+B(n)//2):
            count+=1
            opt=max(value(t)-p*s for t,s in data)
            lower=0
            upper=2*B(n)
            for a in range(n):
                step()
                scores=[(2*n-1-2*a)*t-2*p*s for t,s in data]
                M=max(scores)
                upper=min(upper,M+a*a)
                for (t,s),score in zip(data,scores):
                    if score==M:
                        v=value(t)-p*s
                        assert 2*v==M+a*a-(t-a)**2
                        lower=max(lower,v)
            assert 2*lower<=2*opt<=upper
            if not lower and opt:
                if not miss:print('miss',k,E,n,p,lower,opt,upper,flush=True)
                miss+=1
            if not opt and upper:uncertain+=1
            if 2*lower==upper:exact+=1
    print(k,count,miss,uncertain,exact,ops,flush=True)

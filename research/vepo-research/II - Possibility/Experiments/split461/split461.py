from ext458 import *
from math import prod
from itertools import combinations

def classes(m,tab,y,L):
    if not y or y==m:return 1
    L.charge("class_rows",len(tab))
    return len({tuple(sub(tab[x|z],tab[x]) for z in subsets(y)) for x in subsets(m^y)})

def scorer(t,R,L):
    buckets=[[(k,m,tab) for k,(m,tab) in enumerate(row) if m.bit_count()>1] for row in R]
    cache={}
    values={}
    def score(y):
        if y in values:return values[y]
        L.charge("splits",1,200000)
        L.charge("groups",sum(map(len,buckets)))
        counts=[]
        for i,row in enumerate(buckets):
            v=1
            for k,m,tab in row:
                key=i,k,y&m
                if key not in cache:cache[key]=classes(m,tab,y&m,L)
                v*=cache[key]
            counts.append(v)
        total=sum(counts)+sum(a*b for a,b in combinations(counts,2))
        values[y]=(total,max(counts),sum(counts),tuple(counts))
        return values[y]
    return score

def best(t,R,L):
    score=scorer(t,R,L)
    order,_=profile(t,R,range(t.n),0,L)
    rng=Random(461)
    greedy=0
    for k in range(1,min(15,len(order))+1):
        greedy=min((greedy|v for v in bits(t.optional^greedy)),key=score)
        if k<8:continue
        raw=sum(order[-k:])
        def climb(y):
            while True:
                z=min((y^i^j for i in bits(y) for j in bits(t.optional^y)),key=score,default=y)
                if score(y)<=score(z):return y
                y=z
        chosen=min(map(climb,[raw,greedy]+[sum(rng.sample(order,k)) for _ in range(12)]),key=score)
        yield k,raw,greedy,chosen,score

def show(t,R,L):
    if t.n==6:
        for k,raw,g,y,S in best(t,R,L):
            print(k,[S(v)[0]<<k for v in (raw,g,y)],S(y)[3],hex(y),flush=True)
    return 0
if __name__=="__main__":solve(show)

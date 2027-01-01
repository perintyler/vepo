from functools import cache
from itertools import combinations
from math import comb
from fractions import Fraction as F
from random import Random
rng=Random(150)
charge=0
def tick(n=1):
    global charge
    charge+=n
    assert charge<=490000
def check(n,edges):
    assert len({v for x,j in edges for v in (x,x^(1<<j))})==2*len(edges)
    @cache
    def best(free,es):
        if len(es)<=1:return len(es)
        if len({j for x,j in es})==1:return len(es)
        mx=0
        for j in range(n):
            b=1<<j
            if free&b:
                tick(len(es)+1)
                left,right=[],[]
                for e in es:
                    if e[1]!=j:(right if e[0]&b else left).append(e)
                mx=max(mx,best(free^b,tuple(left))+best(free^b,tuple(right)))
        return mx
    @cache
    def possible(free,es):
        if not es:return True
        used={j for x,j in es}
        for j in range(n):
            b=1<<j
            if free&b and j not in used:
                tick(2*len(es))
                return all(possible(free^b,tuple(e for e in es if bool(e[0]&b)==side))
                           for side in [False,True])
        return free.bit_count()==1
    free=(1<<n)-1
    optimum=best(free,edges)
    assert possible(free,edges)==(optimum==len(edges))
    low=[]
    for k in range(1,n+1):
        hits=[0]*len(edges)
        for S in combinations(range(n),k):
            tick(2*len(edges)+k)
            mask=sum(1<<j for j in S)
            faces={}
            for x,j in edges:
                if mask>>j&1:faces.setdefault(x&~mask,set()).add(j)
            for i,(x,j) in enumerate(edges):
                if mask>>j&1 and len(faces[x&~mask])==1:hits[i]+=1
        assert sum(hits)<=optimum*comb(n,k)
        guaranteed=F(k,n)*(1-F(2**k*(k-1),n-1))
        low.append(F(min(hits),comb(n,k)))
        assert low[-1]>=guaranteed
    return optimum,max(low)
def cube(n):
    return [(x,j) for x in range(1<<n) for j in range(n) if not x>>j&1]
def match(rest,acc):
    tick(1)
    if not rest:
        if acc:yield tuple(acc)
        return
    e,*more=rest
    yield from match(more,acc)
    def vs(x,j):return {x,x^(1<<j)}
    yield from match([a for a in more if vs(*e).isdisjoint(vs(*a))],acc+[e])
data=list(match(cube(3),[]))
print('three cube',len(data),min((F(check(3,e)[0],len(e)),e) for e in data))
words=['0*10','01*1','000*','1*01','10*0','111*','*100','*011']
edges=tuple((int(s.replace('*','0'),2),3-s.index('*')) for s in words)
print('perfect',len(edges),check(4,edges))
for n in [6,7,8]:
    pool=cube(n)
    rng.shuffle(pool)
    seen=set()
    edges=[]
    for x,j in pool:
        tick()
        if x not in seen and (x^(1<<j)) not in seen and rng.randrange(n)<2:
            edges.append((x,j))
            seen.update((x,x^(1<<j)))
    print('seeded',n,len(edges),check(n,tuple(edges)))
print('charge',charge)

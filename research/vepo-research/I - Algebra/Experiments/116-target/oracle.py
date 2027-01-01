from target import compile_target,_tree
from choose import cheapest
from itertools import combinations,product
from collections import Counter
from random import Random
from functools import cache
rng=Random(116)
C=Counter()
def parts(n):
    if not n:yield ();return
    for p in parts(n-1):
        for i in range(max(p,default=-1)+2):yield p+(i,)
for n in range(1,8):
    for p in parts(n):
        @cache
        def trees(i,j):
            if j-i==1:return [(0,0)]
            out=[]
            for k in range(i+1,j):
                a,b,c=set(p[i:k]),set(p[k:j]),set(p[:i]+p[j:])
                d=len((a&b)|(b&c)|(c&a))
                out.extend((max(d,x,y),u+v+2**d) for (x,u),(y,v) in product(trees(i,k),trees(k,j)))
            return out
        w,s,*_=_tree([1<<i for i in p])
        assert min(trees(0,n))==(w,s)
        alternating=any(p[a]==p[c]!=p[b]==p[d] for a,b,c,d in combinations(range(n),4))
        assert (w>=2)==alternating
        C.update(pattern=1,trees=len(trees(0,n)))
def expand(circuit,root):
    @cache
    def rec(k):
        op,*args=circuit.nodes[k]
        if op=='leaf':return (args[1],)
        if op=='or':return sum((rec(a) for a in args),())
        x,y=args
        return tuple(a|b for a,b in product(rec(x),rec(y)))
    return rec(root)
def emit(p,a):return ''.join(s[0] if len(s)==1 else s[1+int(s[0] in a)] for s in p)
for j in range(600):
    n=rng.randrange(1,9)
    def word():return ''.join(rng.choices('ab',k=rng.randrange(3)))
    p=[(rng.randrange(n),word(),word()) if rng.randrange(4) else (word(),) for _ in range(rng.randrange(1,15))]
    costs={g[0]:rng.randrange(-2,3) for g in p if len(g)==3}
    masks=[frozenset(i for j,i in enumerate(costs) if m>>j&1) for m in range(1<<len(costs))]
    y=emit(p,rng.choice(masks)) if j%3 else word()
    good=[a for a in masks if emit(p,a)==y]
    C.update(cases=1,masks=len(masks))
    result=compile_target(p,y,costs)
    if not good:
        assert result is None
        C.update(infeasible=1)
        continue
    def price(a):return sum(costs[i] for i in a)
    v=min(map(price,good))
    opt=[a for a in good if price(a)==v]
    assert (result.price,result.count,result.minimum_count,result.enabled)==(v,len(good),len(opt),opt[0])
    assert Counter(expand(result.choices,result.root))==Counter(good)
    assert Counter(expand(result.choices,result.minimum_root))==Counter(opt)
    C.update(feasible=1,ambiguous=len(good)>1,ties=len(opt)>1)
    shape=lambda p:[(len(g[0]),) if len(g)==1 else (g[0],len(g[1]),len(g[2])) for g in p]
    probes=cheapest(shape(p),shape(p[::-1]),result.choices,result.root,costs)
    got=next((a for _,a in probes if emit(p,a)!=emit(p[::-1],a)),None)
    truth=next((a for a in sorted(good,key=price) if emit(p,a)!=emit(p[::-1],a)),None)
    assert got==truth
    C.update(verified=1,probes=len(probes),all_masks=len(good))
for n in range(1,7):
    good=[]
    for m in product([0,1],repeat=2*n+3):
        x,a,b=m[:3]; ports=m[3:3+n];aux=m[3+n:]
        if '0'*a+'1'*sum(ports)+'0'*(b+x)+'1'*sum(aux)+'0'*x=='0'+'1'*n+'0':good.append(ports)
        C.update(gadgets=1)
    assert len(good)==2 and set(good)=={(0,)*n,(1,)*n}
p=[(i,'','a') for i in [*range(32),*reversed(range(32))]]
w=Counter()
z=compile_target(p,'a'*32,{i:0 for i in range(32)},work=w)
from math import comb
assert z.count==z.minimum_count==comb(32,16) and z.width==1
print(C)
print(z.count,w)

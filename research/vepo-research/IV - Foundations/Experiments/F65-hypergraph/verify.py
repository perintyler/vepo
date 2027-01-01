from itertools import product,combinations
from math import factorial
from fractions import Fraction as Q
from random import Random

def edges(n,d):
    return [frozenset(e) for j in range(2,d+1) for e in combinations(range(n),j)]
def value(w,S):
    return sum(t for e,t in w.items() if e<=S)
def coeff(w,i,sets):
    return sum(t for e,t in w.items() if len(e)==len(sets)+1 and i in e and all(e & s for s in sets))
def groups(c,d):
    return [{i for i,j in enumerate(c) if j==a} for a in range(d)]
def subsets(sets):
    for code in range(1<<len(sets)):
        yield set().union(*(s for i,s in enumerate(sets) if code>>i&1)), (-1)**(len(sets)-code.bit_count())

cases=0
for signs in product([-1,0,1],repeat=4):
    if sum(signs)==0: continue
    w = {e:t for e,t in zip(edges(3,3),signs) if t}
    cases+=1
    d = max(map(len,w))
    p=Q()
    for c in product(range(1-d,d),repeat=3):
        S,*B=groups(c,d)
        if any(coeff(w,i,B) for i in S):
            p+=Q(2**len(S),(2*d)**3)
    assert p >= Q(factorial(d),d**d * 2**(d-1))
    ok=0
    for c in product(range(4),repeat=3):
        A,B=groups(c,2)
        ok+=value(w,A|B)!=value(w,A)+value(w,B)
    assert Q(ok,64)>=Q(1,2**(d+1))
print("exact",cases,flush=True)

def trial(n,w,d,rng):
    reads=0
    def ask(S):
        nonlocal reads
        reads+=1
        return value(w,S)
    S,*B=groups([rng.randrange(d)*(1-2*rng.randrange(2)) for _ in range(n)],d)
    bits=(n-1).bit_length()
    keys = {i:rng.randrange(1<<bits) for i in S}
    def probe(X):
        ans=sum(sign*ask(Y) for Y,sign in subsets([X]+B))
        if d==max(map(len,w)):
            assert ans==sum(coeff(w,i,B) for i in X)
        return ans
    pools=[{i for i in S if keys[i]<1<<j} for j in range(bits+1)]
    totals=list(map(probe,pools))
    chosen=next((pool for pool,t in zip(pools,totals) if t),None)
    if not chosen:return False,reads
    i=sum(1<<b for b in range(bits) if probe({j for j in chosen if j>>b&1}))
    if i not in chosen:return False,reads
    ok=False
    for Y,_ in subsets(B):
        A = {j for j in Y if j<i}
        C = Y-A
        # All positions in these queries are fixed by earlier waves.
        l,r,l1,t,t1=map(ask,[A,C,A|{i},Y,Y|{i}])
        if l!=l1 or l+r!=t or l1+r!=t1:
            ok=True
    if d==max(map(len,w)) and coeff(w,i,B): assert ok
    return ok,reads

stats=[]
rng=Random(650)
for n in (5,8):
    for d in (2,3,4):
        for j in range(4):
            E=edges(n,d)
            w = {e:rng.choice([-1,1]) for e in E if rng.randrange(j+1)==0 or e==E[-1]}
            if not sum(w.values()): w[E[-1]]*=2
            for seed in range(65,71):
                r=Random(seed)
                runs=[trial(n,w,t,r) for t in range(2,5)]
                assert sum(t for _,t in runs)<=900
                stats.append((any(ok for ok,_ in runs),sum(t for _,t in runs)))
print("trials",len(stats),sum(a for a,b in stats),"reads",sum(b for a,b in stats),max(b for a,b in stats))

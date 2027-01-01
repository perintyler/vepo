from proof import *
import random
rng=random.Random(8401)
def build(c,n,helper=False,parity=False):
    k,m=solve(c,n)
    m[3]=32 if helper else (1 if n==1 else 33 if n<6 else 126)
    m[9]=4 if parity else 1
    cols=[list(bits(m[i])) for i in range(len(c))]
    return [tuple(r[j%len(r)] for r in cols) for j in range(n)]
def trace(z,j):
    if j==0:return None if z[3]==32 else (z[3] if z[3]!=64 else 1)
    return 32 if z[3]==32 else None
def misses(seq,y):
    # All inactive gated replies and non-P filings are covered globally.
    fail=sum(trace(y,j) is not None and all(trace(a,j)!=trace(y,j) for a in seq) for j in range(2))
    for t,w in lo.items():
        if not finer(t,P) or t==P:continue
        def fingerprint(z):return tuple(next(s for s in q if s&x) for q,x in zip(t,z))
        q=fingerprint(y)
        if all(fingerprint(a)!=q for a in seq):fail+=w
    return fail
def attack(c,seq):
    single=classify(c)
    x=[v&-v for v in c]
    for i in single:
        m=sum({a[i] for a in seq})
        if i==3:
            x[i]=max(bits(c[i]),key=lambda y:extra3(m,y))
        else:
            x[i]=max(bits(c[i]),key=lambda y:sum(w for r,w in single[i] if all(not(s&y and s&m) for s in r)))
    return max(misses(seq,x[:5]+[a,b]+x[7:]) for a,b in product(bits(c[5]),bits(c[6])))
checks=0
for i,(c,w) in enumerate(categories()):
    for j in range(1,9):
        bound,_=solve(c,j)
        seq=build(c,j,False,i%2)
        assert len(set(seq))==j and all(all(a&x for a,x in zip(s,c)) for s in seq)
        for trial in range(5):
            y=[rng.choice(list(bits(m))) for m in c]
            assert misses(seq,y)<=bound
        if j<=7:
            assert attack(c,seq)==bound
            checks+=1
        if j==1 and i==0:
            assert attack(c,build(c,j,True))<=46
print('direct',checks,'lower witnesses, 320 sampled queries')

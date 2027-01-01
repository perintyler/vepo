from itertools import product,combinations
from collections import Counter
import random
rng=random.Random(157)
stats=Counter()
def charge(key,m=1):
    stats[key]+=m
    assert stats.total()<=4000000
W=list(product(range(3),repeat=2))
def subsets(u):
    for k in range(len(u)+1):yield from combinations(sorted(u),k)
def check(edits,absent):
    U=[set(range(3))-{x[j] for row in edits for x in row} for j in range(2)]
    for M in product(*(list(map(set,subsets(u))) for u in U)):
        probes=[]
        for i,r in enumerate(edits):
            for x in W:
                charge('positions')
                c=1<<i
                for j,b in enumerate(x):
                    if b in U[j]:c|=1<<(2+3*j+b)
                    if b in M[j]:break
                else:c|=1<<(8 if absent or x not in r else 9+3*i+r.index(x))
                probes.append(c)
        goal=0
        for p in probes:goal|=p
        states={0}
        d=0
        while goal not in states:
            d+=1
            charge('extensions',len(states)*len(probes))
            states={s|p for s in states for p in probes}
            assert len(states)<400000
        I=int(any(all(x[j] not in M[j] for j in range(2)) and x not in r for r in edits for x in W))
        T=max(sum(map(len,M))+(1 if absent else I),len(U[0]),len(M[0])+len(U[1]))
        expected=max(len(edits),T) if absent else sum(map(len,edits))+T
        assert expected==d,(edits,M,d,expected)
        charge('certificates')
for r in [[w] for w in W]+[list(p) for p in combinations(W,2)]:
    for absent in (False,True):check([r],absent)
for a,b in combinations(W,2):
    for absent in (False,True):check([[a],[b]],absent)
print(stats,flush=True)
for q in range(3,10):
    s=q-1
    t=s-1
    n=s*s
    m=t*s+1
    h=s*m
    for trial in range(24):
        rows=[rng.randrange(n) for _ in range(t)] if trial else [j*s for j in range(t)]
        used={i//s for i in rows}
        B=max(set(range(s))-used)
        S=set(rows)
        S.update([i for i in range(n) if i//s!=B and i not in S][:t-len(S)])
        assert len(S)==t and all(i//s!=B for i in S)
        clean=[[] for i in range(s)]
        for j in range(m):
            hit={rng.randrange(q) for _ in range(t)} if trial else {1+(j+k)%s for k in range(t)}
            for b in range(s):
                charge('coverage')
                if b+1 not in hit:clean[b].append(j)
        b=max(range(s),key=lambda v:len(clean[v]))
        assert len(clean[b])>=s
        x=B*s+b
        live=sorted(S)+[x]
        lost={B*m+j for j in clean[b][:t]}
        final=B*m+clean[b][t]
        assert max(lost)<final
        seen=set()
        for i in range(s):
            fail=sorted(lost)[i] if i<t else h
            for j in range(min(fail+1,h)):
                charge('word')
                if j in lost:
                    if j==fail:seen.add((j,b+1))
                    continue
                if j//m<B:v=i+1
                elif j//m==B:v=b+1
                else:v=next(row%s+1 for row in live if row//s==j//m)
                seen.add((j,v))
        assert (final,b+1) in seen
        for j in range(h):
            charge('layers')
            local=[v%s+1 for v in live if v//s==j//m]
            U=set(range(1,q)) if not local else {local[0]} if len(local)==1 else set()
            assert j not in lost or U=={b+1}
            assert all((j,v) in seen for v in U)
        assert t+(n-s)+len(lost)+1==n+t
    print('q n h trials gap',q,n,h,24,t,flush=True)
print(stats)

from ties289 import *
from functools import lru_cache
from itertools import groupby
from hashlib import sha256
def project292(path,C,steps,w,rng=None):
    rows={}
    event={}
    previous={}
    strict=set()
    for t,S in enumerate(steps):
        for i in sorted(S):
            e=t,path[i]
            event[i]=e
            rows.setdefault(e,[]).append(i)
            if e[1]in previous and e!=previous[e[1]]:strict.add((e,previous[e[1]]))
            previous[e[1]]=e
    assert len(rows)==167 and len(strict)==16
    G={e:set()for e in rows}
    for a,b in strict:G[a].add(b)
    for c in C:
        w.charge('choices',len(c)**2)
        opt=[(event[-i],event[j])for i in c for j in c if i<0<j and event[j][0]<=event[-i][0]]
        a,b=max(opt,key=lambda ab:(ab[0][0]-ab[1][0],ab[0]==ab[1]))if rng is None else rng.choice(opt)
        G[a].add(b)
    L=scc({i:sorted(row)for i,row in G.items()})[::-1]
    idx={v:k for k,row in enumerate(L)for v in row}
    P={k:{idx[j]for i in row for j in G[i]}-{k}for k,row in enumerate(L)}
    assert all(j<i for i in P for j in P[i])
    return P,L,rows

def pack(P,L,rows,reverse,rule,rng,w):
    succ={i:set()for i in P}
    for i,row in P.items():
        for j in row:succ[j].add(i)
    if reverse:P,succ=succ,P
    @lru_cache(None)
    def depth(i):return max((depth(j)for j in succ[i]),default=0)+1
    key={}
    for i in P:
        a,b,c=depth(i),len(L[i]),len(succ[i])
        key[i]=[(a,b,c),(b,a,c),(c,a,b),(a,c,b)][rule]+(rng.random(),)
    left=set(P)
    plan=[]
    while left:
        batch=[]
        files=set()
        while left and len(files)<8:
            w.charge("lists",len(left))
            i=max((j for j in left if len(L[j])+len(files)<=8 and not P[j]&left and all(v not in files for t,v in L[j])),key=key.get,default=None)
            if i is None:break
            for e in L[i]:
                batch.extend(rows[e])
                files.add(e[1])
            left.remove(i)
        assert batch
        plan.append(batch)
    return plan[::-1]if reverse else plan

def compress(path,C,Q,w):
    source=list(filter(bool,Q))
    best=source
    rng=Random(298)
    for j in range(120):
        P,L,rows=project292(path,C,source,w,rng if j>=8 else None)
        Q=pack(P,L,rows,j%2,(j//2)%4,rng,w)
        verify(path,C,Q,w)
        if len(Q)<len(best):best=Q
        assert len(best)>=21
        if len(best)==21:break
    print("compress",len(source),len(best),j,w)
    return best

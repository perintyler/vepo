from spelling_files import pinned
from spelling_cost import Work,bits,subsets
from spelling_cover import witness,difference
from spelling_roots import polynomial
from collections import Counter
from random import Random
from functools import reduce
from operator import or_

def restrict(q,b,on):
    out={m:v for m,v in q.items() if not b&m}
    if on:
        for m,v in q.items():
            if m&b:out[m^b]=out.get(m^b,0)+v
    return {m:v for m,v in out.items() if v}

def winner(P,x):
    return min(P,key=lambda j:(sum(c for m,c in P[j].items() if m&x==m),j))

def live(Q,x):
    return sum(c for m,c in Q.items() if m&x==m)>0

def masks(P,scope,Q,w,exempt=False):
    # P and Q use off bits (old=1).
    if len(P)==1:return 0,{}
    tests={}
    support=0
    for i in P:
        for j in P:
            if i==j:continue
            row=difference(P[j],P[i])
            row[0]=row.get(0,0)+int(i<j)
            tests[i,j]=row
            for m in row:support|=m
    assert not support&~scope
    hits={}
    def probe(b):
        lo={k:restrict(row,b,False) for k,row in tests.items()}
        hi={k:restrict(row,b,True) for k,row in tests.items()}
        extra=[restrict(Q,b,y) for y in (0,1)] if exempt else []
        for i in P:
            win=[lo[i,j] for j in P if j!=i]
            for j in P:
                if j==i:continue
                w.charge('oracles',1)
                x=witness(win+[hi[j,i]]+extra,scope^b,0,w)
                if x is not None:
                    assert not x&b and winner(P,x)==i and winner(P,x|b)!=i
                    assert not exempt or live(Q,x) and live(Q,x|b)
                    hits[b]=x
                    return
    for b in bits(support):probe(b)
    return support,hits

def guard(t,m):
    if t.fixed:return {0:1}
    old=new=0
    for a,b in m.logic.values():old|=a;new|=b
    if old&new:return {0:1}
    return {0:new.bit_count(),**{b:1 if b&old else -1 for b in bits(old|new)}}

def trace(T,M,menus,scopes,nfiles,mode):
    rng=Random(513)
    flips=[*range(nfiles),*reversed(range(nfiles)),*[rng.randrange(nfiles) for _ in range(512)]]
    x=(1<<nfiles)-1
    flags={n:guard(T[n],M[n]) for n in M}
    count=Counter()
    cache=[{} for _ in range(4)]
    lengths=list(M)
    def scores(n):
        model=M[n]
        return min(menus[n],key=lambda j:sum(row[a&~x] for a,row in model.roots[j]))
    for i in flips:
        x^=1<<i
        for k,db in enumerate(cache):
            for n in list(db):
                if scopes[n][k]>>i&1:
                    count['clear'+str(k)]+=1
                    del db[n]
        for n in lengths if mode=='all' else [rng.choice(lengths)]:
            if not live(flags[n],x):
                count['empty']+=1
                continue
            if len(menus[n])==1:
                count['single']+=1
                continue
            count['variable']+=1
            truth=scores(n)
            for k,db in enumerate(cache):
                if n not in db:
                    count['miss'+str(k)]+=1
                    db[n]=truth
                assert db[n]==truth
    return dict(count)

def main():
    w,u,d=Work(),Work(),Work()
    flags,pairs,stable,T,M,menus=pinned(w)
    scopes={}
    try:
        for n,m in M.items():
            P={j:polynomial([(a,{x^a:y for x,y in row.items()}) for a,row in m.roots[j]],w) for j in menus[n]}
            Q=guard(T[n],m)
            raw=m.optional if len(P)>1 else 0
            diff,hits=masks(P,m.optional,Q,u)
            if len(Q)==1 or all(live(Q,x) and live(Q,x|b) for b,x in hits.items()):valid=hits
            else:_,valid=masks(P,m.optional,Q,d,True)
            scopes[n]=(raw,diff,sum(hits),sum(valid))
            assert not sum(valid)&~sum(hits)
            if raw!=sum(valid):print(n,list(map(int.bit_count,scopes[n])))
    except OverflowError as e:
        print('cut',n,dict(u),dict(d))
        raise
    print('counts',[(sum(bool(s) for s in col),sum(s.bit_count() for s in col),max(sum(s>>i&1 for s in col) for i in range(len(flags)))) for col in zip(*scopes.values())])
    for mode in ('sparse','all'):print(mode,trace(T,M,menus,scopes,len(flags),mode))
    print(dict(w),dict(u),dict(d))
if __name__=='__main__':main()

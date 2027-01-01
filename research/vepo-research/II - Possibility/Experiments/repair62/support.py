from pathlib import Path
import sys,json,math
from collections import Counter
from functools import cache
from itertools import accumulate
base=Path(__file__).resolve().parent.parent
sys.path.extend(str(base/p) for p in ('recourse61','minimax59'))
B,raw=json.loads((base/'minimax59/game.json').read_bytes())
index=sorted((p,b) for p,n,ops in raw for c,b in ops)
ids={k:1<<i for i,k in enumerate(index)}
rows=[(n,[(c,ids[p,b]) for c,b in ops]) for p,n,ops in raw]
V=10**12
def bits(m):
    while m:
        x=m&-m
        yield x
        m-=x

def score(A):
    cost=0
    v=1
    for n,row in rows:
        high=k=0
        for c,b in row:
            if b&A:
                high=c
                k+=1
        v*=n+k
        cost+=high
    return v,cost
def winner(A):
    v,c=score(A)
    return v>=V and c<=20
def completion(P,D,Q,w,files=rows,target=V,E=20):
    # Q is a total positive cap. P includes all paid but potentially unused checks.
    w['dp']+=1
    assert w['dp']<=2500
    menus=[]
    for n,row in files:
        live=[(c,b) for c,b in row if not b&D]
        options={}
        for c in sorted({0}|{c for c,b in live}):
            ok=sum(b for a,b in live if a<=c)
            x=ok&P
            for k,z in enumerate([0,*bits(ok&~P)]):
                x|=z
                if n+x.bit_count()>options.get((c,k),(0,0))[0]:
                    options[c,k]=n+x.bit_count(),x
        # Pareto prune local choices
        keep=[]
        for (c,k),(v,x) in sorted(options.items()):
            if not any(q<=k and size>=v for e,q,size,mask in keep):
                keep.append((c,k,v,x))
        menus.append(keep)
    relax=[[1]*(E+1)]
    for opts in reversed(menus):
        prev=relax[-1]
        cur=[0]*(E+1)
        for c,k,v,x in opts:
            for e in range(c,E+1):
                cur[e]=max(cur[e],v*prev[e-c])
            w['prices']+=max(0,E+1-c)
        relax.append(cur)
    assert w['prices']<=10000000
    front={(0,P.bit_count()):(1,0)}
    for opts in menus:
        relax.pop()
        upper=relax[-1]
        items={}
        w['pairs']+=len(front)*len(opts)
        assert w['pairs']<=25000000
        for (e,q),(v,x) in front.items():
            for c,k,r,y in opts:
                a,b=e+c,q+k
                if a>E or b>Q: continue
                m=r*v
                if m*upper[E-a]<target: continue
                if items.get((a,b),(0,))[0]<m: items[a,b]=m,x|y
        front={}
        highest=[0]*(Q+1)
        for (e,q),(v,x) in sorted(items.items()):
            if highest[q]>=v: continue
            front[e,q]=v,x
            for j in range(q,Q+1):
                if highest[j]>=v: break
                highest[j]=v
        if not front: return None
    q,neg,c,x=min((q,-v,e,x) for (e,q),(v,x) in front.items())
    return x

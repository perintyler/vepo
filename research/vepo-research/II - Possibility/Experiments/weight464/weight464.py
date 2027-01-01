from spelling_cost import Dictionary,Work,bits,subsets
from spelling_roots import retain,polynomial
from select449 import subtract
from length411 import acquire
from random import Random
from collections import Counter
import sys

def hit(edges,L,W):
    support={b:0 for b in W}
    for k,e in enumerate(sorted(edges)):
        for b in bits(e):support[b]|=1<<k
    live=0
    for i in sorted(support,key=lambda b:(W[b],b)):
        L.charge("dominance",live.bit_count())
        if support[i] and not any(support[i]&~support[j]==0 for j in bits(live)):
            live|=i
    edges={e&live for e in edges}
    def value(mask):
        return sum(W[b] for b in bits(mask)),mask.bit_count(),mask
    clauses=[]
    for m in sorted(set(edges),key=lambda m:(m.bit_count(),m)):
        assert m
        L.charge("subset",len(clauses))
        if not any(q&m==q for q in clauses):clauses.append(m)
    memo={():0}
    def search(rows):
        if rows in memo:return memo[rows]
        L.charge("branches",1,200000)
        best=None
        for b in bits(rows[0]):
            L.charge("match",len(rows))
            tail=tuple(r for r in rows if not b&r)
            z=b|search(tail)
            if best is None or value(z)<value(best):best=z
        memo[rows]=best
        return best
    ans=search(tuple(clauses))
    return ans

def witness(query,free,x,L):
    L.charge("nodes",1,200000)
    L.charge("terms",sum(len(q)+1 for q in query))
    live=[]
    zero=one=True
    for q in query:
        c=q.get(0,0)
        hi=lo=both=c
        for m,v in q.items():
            if m:
                if v>0:hi+=v
                else:lo+=v
                both+=v
        if hi<=0:return None
        if lo>0:continue
        zero &= c>0
        one &= both>0
        live.append(q)
    if zero:return x
    if one:return x|free
    weight=Counter()
    for q in live:
        for m,v in q.items():
            for b in bits(m):
                L.charge("votes",1)
                weight[b]+=abs(v)
    b=max(weight,key=weight.get)
    for on in (False,True):
        row=[]
        for q in live:
            v={m:c for m,c in q.items() if not b&m}
            if on:
                for m,c in q.items():
                    if m&b:v[m^b]=v.get(m^b,0)+c
            row.append({m:c for m,c in v.items() if c})
        z=witness(row,free^b,x|(b if on else 0),L)
        if z is not None:return z
    return None

def entries(t,i):
    return sum(1<<(v&t.optional).bit_count() for v in t.columns[i].values() if v&(t.optional|t.fixed))

def minimum(t,L):
    if not t.fixed|t.optional:return [],[],[]
    keep=retain(t,L)
    W={1<<i:entries(t,i) for i in range(t.n)}
    F={1<<i:polynomial(t.roots[i],L) for i in range(t.n)}
    edges={}
    def add(x):
        if not t.fixed|x:return 0
        costs={}
        for i in range(t.n):
            row=t.roots[i]
            L.charge("score",len(row))
            costs[i]=sum(tab[x&m] for m,tab in row)
        opt=min(costs.values())
        e=sum(1<<i for i,c in costs.items() if c==opt)
        edges[e]=x
        return e
    rng=Random(463)
    for x in [0,t.old&t.optional,t.new&t.optional,t.optional]+[rng.getrandbits(t.optional.bit_length())&t.optional for _ in range(32)]:add(x)
    assert edges
    while True:
        selected=hit(edges,L,W)
        seen=selected
        for i in keep:
            b=1<<i
            q=F[b]
            if b&seen:continue
            L.charge("queries",1)
            x=witness([subtract(F[j],q) for j in bits(selected)],t.optional,0,L)
            if x is not None:
                L.charge("counterexamples",1)
                e=add(x)
                assert e and not e&selected
                seen|=e
        if seen==selected:break
    return keep,[i for i in range(t.n) if selected>>i&1],edges

def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    W=Work()
    L=Work()
    totals=Counter()
    try:
        for n in sorted(a.keys()|b.keys()):
            t=Dictionary(n,a[n],b[n],B[n],W)
            k,c,e=minimum(t,L)
            row=[len(k),len(c),sum(entries(t,i) for i in k),sum(entries(t,i) for i in c),len(e)]
            totals.update(dict(enumerate(row)))
            print("cover",n,row,c,L["terms"],L["branches"],flush=True)
    finally:print("totals",n,dict(totals),dict(L),dict(W))
if __name__=="__main__":main()

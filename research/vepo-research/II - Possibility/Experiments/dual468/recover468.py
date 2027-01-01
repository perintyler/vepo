from spelling_cover import entry_count,hit,witness,difference
from spelling_cost import Dictionary,Work,bits,subsets
from spelling_roots import retain,polynomial
from length411 import acquire
from random import Random
from collections import Counter
from bisect import bisect_right
import sys

def local(t,L,B):
    if not (t.fixed|t.optional):return [(0,0,0)]*(B+1)
    rel=retain(t,L)
    W={1<<i:entry_count(t,i) for i in range(t.n)}
    F={1<<i:polynomial(row,L) for i,row in enumerate(t.roots)}
    observed={}
    def observe(x):
        if not (t.fixed|x):return
        if x in observed:return
        vals=[]
        for i,row in enumerate(t.roots):
            L.charge("scores",len(row))
            vals.append(sum(tab[m&x] for m,tab in row))
        low=min(vals)
        changes=Counter()
        for i,v in enumerate(vals):
            if v-low<=B:changes[v-low]|=1<<i
        key=sorted(changes)
        acc=0
        tables=[]
        for z in key:
            acc|=changes[z]
            tables.append(acc)
        observed[x]=key,tables

    rng=Random(463)
    m=t.optional
    for x in [0,m,t.old&m,t.new&m]+[rng.getrandbits(m.bit_length())&m for _ in range(32)]:observe(x)
    def clause(x,b):
        key,tables=observed[x]
        return tables[bisect_right(key,b)-1]
    def improve(s,b):
        seen=s
        before=set(observed)
        for i in rel:
            a=1<<i
            if seen&a:continue
            L.charge("checks",1)
            query=[]
            for j in bits(s):
                q=difference(F[j],F[a])
                q[0]=q.get(0,0)-b
                query.append(q)
            x=witness(query,m,0,L)
            if x is not None:
                assert x not in before
                if x in observed:L.charge("repeat",1)
                observe(x)
                g=clause(x,b)
                assert not s&g
                seen|=g
                L.charge("counterexamples",1)
        return seen!=s
    out=[]
    b=0
    while b<=B:
        L.charge("seen",len(observed))
        s=hit({clause(x,b) for x in observed},W,L)
        value=sum(W[i] for i in bits(s)),s.bit_count()
        if out and value==out[-1][:2]:row=out[-1]
        elif improve(s,b):continue
        else:row=(*value,s)
        stop=min((key[z] for key,_ in observed.values() if (z:=bisect_right(key,b))<len(key)),default=B+1)
        out.extend([row]*(stop-b))
        b=stop
    print("masks",t.n,sorted(observed),flush=True)
    return out

def combine(curves,B,L):
    dp=[(0,0,())]*(B+1)
    for n,row in curves.items():
        points=[j for j in range(B+1) if j==0 or row[j][:2]!=row[j-1][:2]]
        nxt=[]
        for b in range(B+1):
            L.charge("pairs",len(points))
            nxt.append(min((dp[b-j][0]+row[j][0],dp[b-j][1]+row[j][1],dp[b-j][2]+(j,))
                           for j in points if j<=b))
        dp=nxt
    return dp

def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    W,L=Work(),Work()
    curves={}
    try:
        for n in sorted(a.keys()|b.keys()):
            t=Dictionary(n,a[n],b[n],B[n],W)
            row=local(t,L,99)
            curves[n]=row
            print("local",n,[(i,*v) for i,v in enumerate(row) if not i or row[i-1]!=v],L["terms"],L["separation_states"],flush=True)
        dp=combine(curves,99,L)
        assert dp[0][:2]==(20080,455)
        print("global",[(i,*v[:2]) for i,v in enumerate(dp) if not i or dp[i-1][:2]!=v[:2]])
        print("alloc",[(n,j) for n,j in zip(curves,dp[-1][-1],strict=True) if j])
    finally:print("cost",n,dict(W),dict(L))
if __name__=="__main__":main()

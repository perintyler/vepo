from structure788 import *
from itertools import product
from pathlib import Path

def restriction(rows,visible,cost,x,y,w):
    assert abs(x) in visible and abs(y) in visible and abs(x)!=abs(y)
    internal={abs(x),abs(y)}
    while True:
        if len(internal)>16:raise OverflowError("internal")
        related=set()
        neighbors=set()
        for row in rows:
            w.charge('inspect',len(row),2000000)
            if internal&set(map(abs,row)):
                related.add(row)
                neighbors.update(map(abs,row))
        add=neighbors-visible-internal
        if not add:break
        internal.update(add)
    boundary=sorted(neighbors-internal)
    hidden=sorted(internal-visible)
    if len(internal)+len(boundary)>16:raise OverflowError("local")
    assert not any(internal&set(map(abs,r)) for r in rows-related)
    def literals(seq):
        for bits in product((False,True),repeat=len(seq)):
            yield {j if b else -j for j,b in zip(seq,bits)}
    table={}
    for context in literals(boundary):
        for a,b in product((False,True),repeat=2):
            assignment=context|{x if a else -x,y if b else -y}
            best=None
            for h in literals(hidden):
                w.charge('test',sum(map(len,related)),2000000)
                if all(q&(assignment|h) for q in related):
                    val=sum(cost[s] for s in (assignment-context)|h)
                    if best is None or best>val:best=val
            table[frozenset(context),a,b]=best
    return table,boundary,hidden,len(related)

def check(name):
    args,small,vis,s,cost,w=inspect(name)
    i,j=s[1459],s[1464]
    assert {k for k,v in s.items() if abs(v) in {abs(i),abs(j)}}=={1459,1464}
    t,b,h,l=restriction(small,vis,cost,i,j,w)
    print('local',name,b,h,l,len(t),dict(w))
    guards=[1416,1417,1428,1449,1450]
    assert set(b)=={s[k] for k in guards}
    seen=Counter()
    for (ctx,x,y),v in t.items():
        if not x and not y:assert v is None
        if x and not y:
            assert (v is not None)==(max(ctx)<0)
            if v is not None:assert v==t[ctx,False,True]==1
        seen[x,y,v]+=1
    print('table',list(seen.items()))
    # Independently recover the whole layer counts via the spectrum and vote pass.
    from effect_consensus import Layer
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    q=Layer(z,d,[k for _,_,k in args[-1]])
    assert z.signs==s
    n=q.total
    u,v=q.freq[1459],q.freq[1464]
    pair=n-v
    fixed=u+v-n
    unmatched=v-u
    assert min(pair,fixed,unmatched)>=0 and 2*pair+fixed+unmatched==n
    print('partition',name,d,n,pair,fixed,unmatched)
    print('rates',name,d,pair/n,fixed/n,unmatched/n,dict(q.work))

def controls():
    # A hidden price difference invalidates a purely logical swap.
    w=Budget()
    rows={frozenset((-1,3)),frozenset((1,-3))}
    t,b,h,l=restriction(rows,{1,2},Counter({3:1}),1,2,w)
    assert t[frozenset(),1,0]==1 and t[frozenset(),0,1]==0
    # Hidden path to a boundary beyond one hop.
    rows|={frozenset((-3,4)),frozenset((-4,5))}
    t,b,h,l=restriction(rows,{1,2,5},Counter(),1,2,w)
    assert b==[5] and h==[3,4] and t[frozenset([-5]),1,0] is None
    assert t[frozenset([-5]),0,1]==0
    print('controls',dict(w))
if __name__=='__main__':
    import sys
    controls()
    check(sys.argv[1])

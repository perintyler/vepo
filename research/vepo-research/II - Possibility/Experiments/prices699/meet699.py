from prices699 import *
def half(ix,ids,w):
    charges=[ix.p.chunks[ix.opts[ix.U[i]][1]] for i in ids]
    by=defaultdict(dict)
    for m in range(1<<len(ids)):
        w.charge('terms',len(ids))
        paths=set()
        b=0
        mask=0
        for i,(name,_,n) in enumerate(charges):
            if m>>i&1:
                paths.add(name)
                b+=n
                mask|=1<<ids[i]
        by[len(paths),m.bit_count()][b]=mask
    return by
def match(left,right,q,w):
    a,b,c=q
    for (f,g),first in left.items():
        w.charge('keys',1)
        second=right.get((a-f,c-g))
        if not second:continue
        if len(first)>len(second):first,second=second,first
        for t,v in first.items():
            w.charge('membership',1)
            if b-t in second:return v|second[b-t]
def run(ix):
    w=Work()
    G=collect(ix)
    ids=[]
    for g in sorted(G,key=lambda g:-len(g)):
        if len(ids)+len(g)<=17:ids.extend(i for i,n in g)
    assert len(ids)==17
    X=half(ix,ids,w)
    Y=half(ix,sorted(set(range(34))-set(ids)),w)
    print('meet',sum(map(len,X.values())),sum(map(len,Y.values())),dict(w))
    p=Prices(ix)
    rng=Random(6991)
    local=defaultdict(list)
    for j in range(71):
        sh,u=normal({c for c,d in ix.select(j,w)})
        local[sh].append((j,u))
    success=Counter()
    for i in range(240):
        key=rng.randrange(p.size)
        amounts,k=p.select(key)
        if i%2:
            change=(0,rng.randint(-3500,3500),0)
            amounts={plus(c,change) for c in amounts}
        sh,u=normal(amounts)
        yes=False
        for j,v in local[sh]:
            mask=match(X,Y,minus(u,v),w)
            if mask is not None:
                assert {c for c,d in ix.select(71*mask+j,w)}==amounts
                yes=True
                break
        try:r=p.rank(amounts)
        except ValueError:assert not yes
        else:assert yes and p.select(r)[0]==amounts
        success[i%2,yes]+=1
    print('outcomes',dict(success),dict(w))
if __name__=='__main__':run(Index(*join()))

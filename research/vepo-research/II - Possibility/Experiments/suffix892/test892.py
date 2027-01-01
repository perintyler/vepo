from suffix892 import *
from random import Random
rng=Random(892)
count=reject=hits=0
for k in range(180):
    V=list(range(1,7))
    a=dict.fromkeys(V,False)
    b={i:rng.choice([True,True,False]) for i in V}
    def term(n):return tuple(rng.choice([-1,1])*rng.choice(V) for _ in range(n))
    rows={q for q in (term(3) for _ in range(13)) if valid(a,[q]) and valid(b,[q])}
    rows.update(pins(a)&pins(b))
    chunks=[(0,term(2),1) for _ in range(rng.randrange(10))]
    obs={j:q for j,(_,q,_) in enumerate(chunks)}
    D=sum(b.values())
    L=rng.randrange(D+1);H=rng.randrange(L,D+1)
    try:index=Index(a,b,rows,chunks,L,H,{})
    except OverflowError as exc:
        assert str(exc) in ['hidden cycle','hidden width','weighted hidden class']
        reject+=1
        continue
    oracle=defaultdict(set)
    for vals in product([False,True],repeat=len(V)):
        y=dict(zip(V,vals))
        if valid(y,rows):oracle[frozenset(labels(y,obs))].add(sum(vals))
    valid_set={q for q,degrees in oracle.items() if any(L<=v<=H for v in degrees)}
    assert len(valid_set)==index.n
    for n in range(index.n):
        out={}
        q=frozenset(index.walk(n,out))
        valid_set.remove(q)
        assert (min(oracle[q]),max(oracle[q]))==(out['lo'],out['hi'])
        back={}
        index.walk(None,back,q)
        assert back['rank']==n
        hits+=1
    assert not valid_set
    count+=1
print(count,reject,hits)

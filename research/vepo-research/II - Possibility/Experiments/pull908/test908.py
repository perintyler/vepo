from pull908 import *
from random import Random
rng=Random(897)
count=reject=hits=ranks=0
for k in range(400):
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
    try:index=Dual(a,b,rows,chunks,L,H,{})
    except OverflowError as exc:
        assert str(exc) in ['hidden cycle','hidden width','weighted hidden class']
        reject+=1
        continue
    oracle=defaultdict(set)
    for vals in product([False,True],repeat=len(V)):
        y=dict(zip(V,vals))
        if valid(y,rows):oracle[frozenset(labels(y,obs))].add(sum(vals))
    valid_set={q for q,degrees in oracle.items() if any(L<=v<=H for v in degrees)}

    for prices,origin in [([0]*len(chunks),set()),([rng.randrange(-2,3) for _ in chunks],set(rng.sample(range(len(chunks)),len(chunks)//2)))]:
        table=Table(index,chunks,prices,origin,Budget())
        t=Pull(index,chunks,prices,origin,Budget())
        assert t.result==table.result
        assert t.values[t.output]==table.values[table.output] and t.fee==table.fee
        if valid_set:
            scores=Counter(sum(prices[j] for j in q^origin) for q in valid_set)
            assert table.result[:2]==(min(scores),scores[min(scores)])
            hits+=1
            expected={q for q in valid_set if sum(prices[j] for j in q^origin)==min(scores)}
            for rank in range(table.result[1]):
                out={}
                q=choose(index,table,rank,out)
                expected.remove(q)
                assert (out['lo'],out['hi'])==(min(oracle[q]),max(oracle[q]))
                ranks+=1
            assert not expected
        else:assert not table.result
    count+=1
print(count,reject,hits,ranks)
# Two point alternatives, not a two-step slack.
a={1:False,2:False}
b={1:True,2:True}
t=Dual(a,b,{(1,-2),(-1,2)},[(0,(1,),1)],1,1,{})
p=Pull(t,[(0,(1,),1)],[0],set(),Budget())
assert p.result is None and p.values[p.output][1] is None

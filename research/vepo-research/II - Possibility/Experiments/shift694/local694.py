from sample694 import *
from itertools import product
def check():
    p,doc,x,cands,U=setup()
    R=better(p,doc,x,cands,U,False)
    assert len(R)==515 and {4,5}<=R.keys()
    G={3,4,5}
    remaining=U-{3}
    passive={i:j for i,j in R.items() if i not in G}
    assert prove(p,doc,x,cands,U,passive)==U
    assert prove(p,doc,x,cands,remaining,R)==remaining
    assert whole(x,U|R.keys(),p.base)
    assert not G&set(doc['coordinates'])
    assert {q for q in p.final if scope(q)&G}=={(-3,4),(-3,5)}
    assert not any(scope(q)&G for q in p.base)
    ids={j for j,r in p.obs.items() if scope(r)&G}
    assert ids=={3,4,6} and all(scope(p.obs[j])<=G for j in ids)
    other=set(doc['retained'])|set().union(*(cands[i] for i in remaining))
    assert not {p.chunks[j][0] for j in ids}&{p.chunks[j][0] for j in other}
    rng=Random(6941)
    w=Work()
    effects=set()
    for values in product([False,True],repeat=3):
        old=dict(zip(sorted(G),values))
        new=ImageFront(old,set(),{(-3,4),(-3,5)},{k:p.callers[k] for k in ids&p.callers.keys()},[p.chunks[j] for j in sorted(ids)])
        entries=new.effects()
        assert len(entries)==1
        (price,local),(v,z)=next(iter(entries.items()))
        assert v==old
        change={sorted(ids)[j] for j in local}
        effects.add(frozenset(change))
        I={i for i in remaining if rng.randrange(2)}
        T={i for i in passive if rng.randrange(2)}
        pair=ImageFront(toggle(x,I|T)|old,p.base,p.final,p.callers,p.chunks)
        J=frozenset(change).union(*(cands[i] for i in I))
        assert set(pair.effects())==predict(p,J,len(I)+price[2])
        for k,n in pair.work.items():w.charge(k,n)
        print('local',values,sorted(change),price)
    print('product',len(remaining)+len(passive)+len(G),len(effects)<<len(remaining),dict(w))
if __name__=='__main__':check()

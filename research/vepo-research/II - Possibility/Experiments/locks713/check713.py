from main713 import *
from preference_cores import simplify_units
def run():
    args=data("double")
    x,B,F,D,K=args
    family=EffectFamily(*args)
    f=Fail(family)
    z,root=f.blockers()
    rows=[z.select(root,k)[0] for k in range(z.sizes[root[0]])]
    assert len(rows)==56
    cases=set(rows)
    for L in rows:
        for i in L:cases.add(L-{i})
    rng=Random(7131)
    cases.update(frozenset(j for j in f.variables if rng.randrange(100)<p) for p in [1,10,50] for _ in range(20))
    assert len(cases)<=512
    w=Work()
    tally=Counter()
    index={i:[] for i in f.variables}
    for r in rows:
        for i in r:index[i].append(r)
    for L in sorted(cases,key=lambda s:(len(s),sorted(s))):
        bad=f.check(L)
        node=f.root
        while node>=2:
            i,l,h=f.nodes[node]
            tally["nodes"]+=1
            node=h if i in L else l
        for r in rows:
            tally['test']+=1
            if r<=L:break
        else:assert not bad
        def postings():
            for i in sorted(L):
                tally['keys']+=1
                for r in index[i]:
                    tally['post']+=1
                    if r<=L:return True
            return False
        assert postings()==bad
        q=direct(args,L)
        assert bool(q.plans)!=bad
        if bad:
            pins={i:K[i][1] for i in L}
            clauses=set(F)|signed(pins,labels(x,pins))|signed(D,labels(x,D))
            if simplify_units(sorted(clauses),w) is None:tally['unit']+=1
        else:
            d,o,y=q.witness(min(q.plans))
            assert L.isdisjoint(d)
        tally["no" if bad else "yes"]+=1
        merge(w,q.work)
    print(len(cases),dict(tally),dict(w))
    print('blockers',sorted(sorted(L) for L in rows))
if __name__=='__main__':run()

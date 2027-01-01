from direct664 import *
from law_projection import batches,joint
from order_blocks import Work
from random import Random
from itertools import product
from repair_rules import valid,labels
from proof636 import model
from price_pruning import refuted
from audit662 import readresults

def tiny():
    rng=Random(664)
    states=[dict(enumerate(bits,1)) for bits in product((False,True),repeat=5)]
    total=0
    for _ in range(180):
        V=set(states[0])
        def row():return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2))
        B={row() for _ in range(2)}
        T={row() for _ in range(4)}-B
        D={j:row() for j in range(4)}
        def patterns(rows):return {frozenset(labels(x,D)) for x in states if valid(x,rows)}
        target=patterns(B|T)
        if not target:continue
        U,F,M=encode(V,B,D)
        a=LawIndex(U,F,T,M)
        answers=set()
        for b in product((False,True),repeat=len(T)):
            z=frozenset(i for i,t in enumerate(b) if t)
            if patterns(B|{a.options[i] for i in z})==target:answers.add(z)
            total+=1
        assert answers=={a.select(i) for i in range(a.count)}
    print('tiny',total)
def check(p,V,B,T,D,C):
    U,F,M=encode(V,B,D)
    a=LawIndex(U,F,T,M)
    P=a.projection
    H={frozenset(a.options[i] for i in c) for c in a.cuts}
    assert all(any(t<=c for t in H) for c in C)
    w=Work()
    h=Work()
    queries={}
    for callers,chunk in batches(P.weak,P.full,w):
        g,edges=joint(U,F,a.options,M,callers,h)
        for parts in chunk:
            for q in product(*parts):
                mask=sum({g[j] for j in q})
                w.charge('scan',len(edges))
                terms={t for m,t in edges if m&mask==m}
                assert terms
                for c in a.cuts-queries.keys():
                    if all(c&t for t in terms):queries[c]=q
    assert set(queries)==a.cuts
    splits=0
    for c in sorted(queries,key=sorted):
        q=queries[c]
        pins=tuple(M[j][0] for j in q)
        denied={a.options[i] for i in c}
        x=model(U,sorted(F|(T-denied)),tuple(-t for t in pins),[],Work())
        assert x and valid(x,B) and {t for t in T if not valid(x,[t])}==denied
        active=labels(x,D)
        assert all((j//2 in active)==(j%2==0) for j in q)
        if not refuted(sorted(F|T),[pins],w)[0]:
            splits+=1
            proof=refuted(sorted(F|T),[pins+(t,) for j in sorted(U) for t in (j,-j)],w)
            assert any(x0 and y0 for x0,y0 in zip(proof[::2],proof[1::2]))
        print('witness',json.dumps([p,q,sorted(denied),hex(sum(1<<i for i in V if x[i]))]))
    print('checked',p,len(C),len(H),len(C&H),splits,dict(w))
if __name__=='__main__':
    tiny()
    data=readresults()
    for args in trials():
        if args[0][0]>16:check(*args,data[args[0]])

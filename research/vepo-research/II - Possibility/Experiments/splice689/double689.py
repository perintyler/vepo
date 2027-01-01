from splice689 import *
def undo(a,out,C,w):
    (c,d)=min(out)
    m={989,995}
    assert {j for j,q in a.obs.items() if scope(q)&m}=={609,615}<=d
    assert not {609,615}&a.D.keys()
    tests=[]
    for r in sorted(a.F):
        if scope(r)&m:
            q=tuple(literal(i,0 if abs(i) in m else 1) for i in r)
            tests.append((-key(615),*(-i for i in q)))
    assert all(refuted(sorted(C),tests,w))
    print('pair',len(tests),dict(w))
    C.add((key(615),))
    f,res=simplify_units(sorted(C),w)
    I=set().union(*(d for c,d in out))
    tests=[(-key(j) if j in a.input else key(j),) for j in sorted(I)]
    hits=refuted(sorted(C),tests,w)
    print('derived',sum(hits),[j for j,h in zip(sorted(I),hits) if not h],dict(w))
    C.update((-t,) for (t,),ok in zip(tests,hits) if ok)
    return simplify_units(sorted(C),w)[0]
if __name__=='__main__':
    a,S,out=active()
    C,f,free=infer(a,out,Work(),1,False)
    w=Work()
    f=undo(a,out,C,w)
    probe(a,out,C,f,w)

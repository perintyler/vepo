from joint696 import *
def response(p,I,extras,block,payload):
    predicted=set()
    for m in [block,H]:
        D=extras|{i+39 for i in block}
        if m==H:D|={331,343}|{i+39 for i in payload}
        predicted.update(predict(p,D,len(m)+len(I)))
    return {(c,d) for c,d in predicted if not any(v!=c and all(i<=j for i,j in zip(v,c)) for v,e in predicted)}
def validate(p,x,cand,E,extra):
    rng=Random(696)
    w=Work()
    for k,block in enumerate(list(subsets(A))+[A]*8):
        I=set(E) if k==7 else {i for i in sorted(E) if rng.randrange(2)}
        T=set(extra) if k==7 else {i for i in sorted(extra) if rng.randrange(2)}
        payload=set(P) if k==7 else set() if k==8 else {i for i in sorted(P) if rng.randrange(2)}
        J=frozenset().union(*(cand[i] for i in I))
        goal=response(p,I,J,block,payload)
        z=toggle(x,I|T|block|payload)
        index=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        assert set(index.effects())==goal and len(goal)==(5 if block==A else 3)
        for t,n in index.work.items():w.charge(t,n)
        print("case",k,len(I),len(payload),sorted(c for c,d in goal))
    print('audit',dict(w))
    signatures=set()
    for block in subsets(A):
        for payload in subsets(P):
            w.charge('signatures',10)
            signatures.add(frozenset(response(p,set(),frozenset(),block,payload)))
    print('frontiers',len(signatures),len(signatures)<<len(E))
if __name__=='__main__':
    p,doc=instance()
    x=p.witness(p.anchor)
    validate(p,x,*certify(p,doc,x))

from relative665 import *
from dd665 import measure
def chain(p,V,B,T,D,C,doc):
    if doc is None:return
    base,rep,seen,hidden,keep=doc
    ordered=sorted(T)
    options=[tuple(rep[t] for t in r) for r in ordered]
    w=Work()
    s=Work()
    menu=set(C)
    bycut={}
    for i in range(0,len(keep),32):
        H=dict(enumerate(keep[i:i+32]))
        try:masks,edges=joint(seen|hidden,base,options,H,set(H),w)
        finally:print("piece",i,dict(w))
        for j,q in H.items():
            terms={t for m,t in edges if m==masks[j]}
            assert terms
            for ids in dual(terms,s):
                c=frozenset(ordered[k] for k in ids)
                menu.add(c)
                bycut[c]=q
    cuts=minimal(menu,s)
    assert all(cuts)
    prev=old(p)
    if prev is not None:assert prev==cuts
    print('joined',p,len(C),len(cuts),len(C&cuts),dict(w),dict(s))
    print('result',json.dumps([p,sorted(map(sorted,cuts))]))
    print('pins',json.dumps([p,[[sorted(c),bycut[c]] for c in sorted(cuts-C,key=sorted)]]))
    measure(p,T,cuts)
if __name__=='__main__':
    positive=readresults()
    for args in trials():
        if args[0]!=(16,0):continue
        p=args[0]
        C=positive[p]
        chain(*args,C,solve(*args,C))

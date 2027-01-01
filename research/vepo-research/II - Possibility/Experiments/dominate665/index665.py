from prune665 import *
from law_projection import joint,dual,minimal
from nav661 import book
from pathlib import Path
def old(p):
    lines=(Path(__file__).parent.parent/'absence664/direct.log').read_text().splitlines()
    return next(({frozenset(map(tuple,c)) for c in data} for key,data in (json.loads(l[7:]) for l in lines if l.startswith('result ')) if tuple(key)==p),None)

def chain(p,V,B,T,D,C,doc):
    if doc is None:return
    base,rep,seen,hidden,keep=doc
    ordered=sorted(T)
    options=[tuple(rep[t] for t in r) for r in ordered]
    w=Work()
    s=Work()
    menu=set(C)
    bycut={}
    for i in range(0,len(keep),16):
        H=dict(enumerate(keep[i:i+16]))
        masks,edges=joint(seen|hidden,base,options,H,set(H),w)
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
    n,rank,unrank,hist,irr,free,thin,sizes=book(cuts,T,s)
    print('profile',p,len(T),len(T)-free,free,sum(hist.values()),sum(irr.values()),min(hist),hist[min(hist)],sizes)
    return cuts,bycut
if __name__=='__main__':
    positive=readresults()
    for args in trials():
        p=args[0]
        C=positive[p]
        try:chain(*args,C,solve(*args,C))
        except OverflowError as exc:print('overflow',p,repr(exc))

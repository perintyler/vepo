from pack695 import *
from sample694 import better,predict,audit as compare
from pathlib import Path
import json
def selected():
    return set(json.loads(next(l for l in Path(__file__).with_name('pack.log').read_text().splitlines() if l.startswith('best ')).split(' ',2)[2].split(' {')[0]))
def prove(p,doc,x,U,opts):
    V=set(doc['coordinates'])
    S=set(doc['retained'])
    b={p.chunks[j][0] for j in S}
    audit(p,x,V,b,U,opts)
    special=1205
    ids={832,860}
    assert special not in V and all(special not in scope(p.obs[t]) for i in U for t in opts[i][1]|{opts[i][0]})
    assert scope(p.obs[860])=={special}
    paths={p.chunks[j][0] for j in ids}
    assert len(paths)==2 and not paths&b
    for i in U:
        j,h,c=opts[i]
        assert not paths&{p.chunks[k][0] for k in h if p.chunks[k][0]!=p.chunks[j][0]}
    cands={i:{opts[i][0]} for i in U}|{special:ids}
    E=U|{special}
    R=better(p,doc,x,cands,E,False)
    protect=set().union(*(opts[i][1]|opts[i][2] for i in U))
    R={i:j for i,j in R.items() if all(i not in scope(p.obs[t]) for t in protect)}
    for count in range(2):
        free=E|R.keys()
        varying={j for j,r in p.obs.items() if truth(x,free,r)}
        w=Work()
        f,_=simplify_units(sorted(p.final|signed({j:r for j,r in p.callers.items() if j not in varying},p.active)),w)
        f.add(TRUE)
        if all(f.issuperset(p.obs[j]) if j in p.active else any(-t in f for t in p.obs[j]) for j in ids):break
        R={i:j for i,j in R.items() if all(i not in scope(r) for r in p.callers.values())}
    else:raise ValueError('caller')
    assert whole(x,free,p.base)
    assert not protect&varying and not S&varying
    for i,j in R.items():assert {abs(t) for t in truth(x,free,p.obs[j])}=={i}
    for i in E:
        affected={j for j,r in p.obs.items() if i in scope(r) and truth(x,free,r)}
        assert affected==cands[i] and not affected&p.callers.keys()
        for j in affected:assert {abs(t) for t in truth(x,free,p.obs[j])}=={i}
    for c,d,m in p.records:
        assert m<=V
        y=toggle(x,m)
        assert whole(y,set(R),p.final)
        for j,r in p.obs.items():
            old,new=truth(x,set(R),r),truth(y,set(R),r)
            if j in d:assert old!=new and not old and not new
            else:assert old==new
    print('product',len(E),len(R),len(varying),len(protect),count,dict(w))
    return cands,E,R
def trial():
    p,d=instance()
    x=p.witness(p.anchor)
    opts=costs(p,x,set(d['coordinates']),{p.chunks[j][0] for j in d['retained']})
    cands,E,R=prove(p,d,x,selected(),opts)
    compare(p,x,cands,E,R)
    for I in [{79},{316},{79,316},{79,366},{290,300},{300,301}]:
        z=toggle(x,I)
        if not valid(z,p.base):continue
        alt=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        results=set(alt.effects())
        J=frozenset(opts[i][0] for i in I)
        print('rival',sorted(I),results==predict(p,J,len(I)),len(results),sorted((c,sorted(d^p.paid)) for c,d in results)[:4])
if __name__=='__main__':trial()

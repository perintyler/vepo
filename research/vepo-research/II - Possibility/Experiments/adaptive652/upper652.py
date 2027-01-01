from anchor652 import *

def prove(parts,idx,w):
    live=set()
    used=set()
    for (V,C,G,D,K,P,plan),(gs,tab,_,_) in zip(parts,idx,strict=True):
        paths=set()
        for g in gs:used.update(scope(g))
        for bad,entries in tab.items():
            old=C+[g for g in G if g not in bad]+[(-t,) for g in bad for t in g]
            bounds=[]
            for M,L,items in entries:
                for r in L:used.update(scope(r))
                feas=old+[tuple(-t for t in r) for r in L]
                rows=defaultdict(list)
                for p,e,n in items:rows[p].append(tuple(-t for t in e))
                paths.update(rows)
                lo=sum(refuted(feas+missing,[()],w)[0] for missing in rows.values())
                bounds.append(((len(M),lo,sum(n for p,e,n in items if not e)),(len(M),len(rows),sum(n for p,e,n in items))))
            for i,(lo,hi) in enumerate(bounds):
                for j,(a,b) in enumerate(bounds):
                    if i!=j:assert not ok(lo,b),(bad,bounds)
            if len(bounds)>1:print('interval',bad,bounds)
        assert paths.isdisjoint(live)
        live.update(paths)
    return used
if __name__=='__main__':
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        parts=pieces(F,G,D,K,Work())
        idx,H,N=index(parts,Work())
        w=Work()
        U=prove(parts,idx,w)
        print("masks",p,len(U),sorted(U),dict(w))

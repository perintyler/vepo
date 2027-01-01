from merge415 import *

def beam(t,old,curve,width,rev,L):
    start=t.opt if rev else 0
    initial=old^start
    mass=t.mass(t.queries)
    costs=[mass+sum(tab[initial&m] for m,tab in terms) for terms in t.costs]
    link={x:[] for x in onebits(t.opt)}
    for i,terms in enumerate(t.costs):
        for m,tab in terms:
            for x in onebits(m):
                link[x].append((i,m,tab))
    keep={start:(0,0,(),costs)}
    for _ in range(len(curve)-1):
        cand={}
        for state,(peak,total,seq,v) in keep.items():
            d=old^state
            for bit in onebits(state if rev else state^t.opt):
                y=state^bit
                if y in cand:
                    w=cand[y][-1]
                else:
                    w=v.copy()
                    L.add("terms",len(link[bit]))
                    L.add("vectors",len(v))
                    for i,m,tab in link[bit]:
                        w[i]+=tab[(d^bit)&m]-tab[d&m]
                e=(min(w) if old^y else 0)-curve[y.bit_count()]
                assert e>=0
                q=max(e,peak),e+total,seq+(bit,),w
                if y not in cand or q<cand[y]:
                    cand[y]=q
        keep=dict(sorted(cand.items(),key=lambda z:z[1])[:width])
    peak,total,seq,_=next(iter(keep.values()))
    if rev:seq=seq[::-1]
    p=pathcost(t,old,seq)
    e=[v-w for v,w in zip(p,curve)]
    assert (peak,total)==(max(e),sum(e))
    return peak,total,seq

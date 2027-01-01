from slice417 import *
from track416 import beam
from copy import copy

def pin(ts,quota,names,L):
    i5=next(i for i,(t,_) in enumerate(ts) if t.k==5)
    v=[point(0,0)]
    idx=[]
    offset=0
    for i,(t,old) in enumerate(ts):
        idx.append(offset)
        if i!=i5:
            u=best(roots(t,old,L))
            v=combine(v,[(w,x<<offset,g<<offset,h<<offset) for w,x,g,h in u],L)
        offset+=len(t.keys)
    z,q,g,h=v[quota]
    chosen=[(q>>j)&t.opt for j,(t,_) in zip(idx,ts)]
    t,old=ts[i5]
    chosen[i5]=sum(t.index[s.encode()] for s in names)
    assert chosen[i5]&t.opt==chosen[i5] and chosen[i5].bit_count()==len(names)
    print("pivot",quota,z,t.choose(old^chosen[i5])[0],g.bit_count(),h.bit_count())
    return chosen

def restrict(t,old,free):
    assert free&t.opt==free
    u=copy(t)
    u.fixed=old&~free
    u.opt=free
    u.costs=[[(m&free,{x:tab[x|(m&u.fixed)] for x in masks(m&free)}) for m,tab in terms] for terms in t.costs]
    return u,old

def limits(ts,chosen,opt):
    L=Lim()
    for after in (False,True):
        sub=[restrict(t,old^x,t.opt^x) if after else restrict(t,old,x) for (t,old),x in zip(ts,chosen)]
        curves=[option(t,old,(0,0),L) for t,old in sub]
        ls,out=outside(curves,L)
        target=opt[-len(ls):] if after else opt[:len(ls)]
        e=[v-w for v,w in zip(ls,target)]
        bnds=[(grid(c,r,target,L)[0],t.k) for c,r,(t,_) in zip(curves,out,sub) if len(c)>1]
        print("conditional",after,max(e),e.index(max(e)),sorted(bnds,reverse=True)[:8])
        yield sub,curves,target
    print("pin work",dict(L))

NAMES5="token stage retry guard start spans bytes build admit merge".split()
def score(ts,opt,order):
    z=sequence(order,ts)
    e=[v-w for v,w in zip(z,opt,strict=True)]
    assert min(e)==0 and len(set(order))==len(order)==len(opt)-1
    return max(e),e.index(max(e)),sum(e)

if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    L=Lim()
    opt,_=outside(curves,L)
    chosen=pin(ts,598,NAMES5,L)
    order=sorted(saved(ts),key=lambda p:not (chosen[p[0]]&p[1]))
    print("stable",score(ts,opt,order))
    phases=list(limits(ts,chosen,opt))

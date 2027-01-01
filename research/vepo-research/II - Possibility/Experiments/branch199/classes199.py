from factor195 import *
from math import prod
def profiles(d,roots,flag,branch=False):
    # Group source prefixes by target-population vectors with accumulated costs.
    start=((False,tuple(roots),1),)
    states={(False,start):(1,0)}
    for i,b in enumerate(d.order):
        new={}
        for (x,T),(n,z) in states.items():
            W.charge("row",4*len(T))
            for j in (0,2):
                out=Counter()
                for y,refs,v in T:
                    for k in (j,j+1):
                        temp=[]
                        for l,(c,t) in enumerate(refs):
                            q=k&1 if branch and l else k
                            temp.append(plus(d.edges[t][q],c) if d.var[t]==i else (c,t))
                        if INF not in temp:out[y or bool(b&flag and k&1),tuple(temp)]+=v
                if out:
                    key=x or bool(j and b&flag),tuple(sorted((y,r,w)for(y,r),w in out.items()))
                    a,_=new.get(key,(0,0))
                    new[key]=a+n,z|(b if j else 0)
        if len(new)>250000:raise OverflowError
        states=new
    for (x,T),v in states.items():
        yield x,[(y,tuple(c for c,t in r),m)for y,r,m in T],v

def pieces(p,h):
    *branches,iso=parts(p,h)
    body=sum(p)^iso^sum(branches)
    project=lambda m:{b:p[b]&m for b in bits(m)}
    d,F=modes(project(body),h)
    core=list(profiles(d,F,h))
    tables=[]
    for m in branches:
        d,H,*_=solve(project(m))
        rows={}
        for x,vals,(n,z) in profiles(d,[H,H],m,True):
            delta=Counter()
            base=0
            for y,(k,l),v in vals:
                if not y:empty=k
                delta[k-l]+=v
                base+=v*l
            key=(empty,tuple(sorted(delta.items())))
            rows[key]=(rows.get(key,(0,0))[0]+n,z)
        tables.append((m,rows,base))
    return iso,core,tables
if __name__=='__main__':
    t,p,rr=next(inputs())
    iso,core,tables=pieces(p,1<<75)
    print('core',len(core),sum(n for x,T,(n,z) in core))
    print('sizes',Counter((m.bit_count(),len(tab),sum(n for n,z in tab.values()))for m,tab,base in tables))
    print('thresholds',Counter(g-e for x,T,v in core for y,(_,a,b,e,g),n in T if y))
    print(W)

from truth664 import *
from caller_projection import fold
from collections import defaultdict
from math import prod
def reduce0(p,U,F,T,M):
    w=Work()
    s=Work()
    sel={OFFSET+j for j in M}
    links=[(-OFFSET-j,*r) for j,r in sorted(M.items())]
    pending,R,_=eliminate(U,sorted(F|T)+links,w,100)
    req=defaultdict(list)
    for r in R:
        q=tuple(M[-t-OFFSET][0] for t in r if -t in sel)
        req[q].append(r)
    queries=list(req)
    proof=refuted(sorted(F),queries,s)
    live=[r for q,b in zip(queries,proof) if not b for r in req[q]]
    folded,alias=fold(live,sel)
    print('partial',p,len(pending),len(R),len(live),len(folded),len(set(alias.values())),dict(w),dict(s))
    if pending:
        stats=Counter(t for r in folded for t in r)
        print('pivots',p,sorted((stats[i]*stats[-i],i,stats[i],stats[-i]) for i in pending)[:4])
    pending,Z,_=eliminate(pending,folded,w,1000000)
    if pending:raise OverflowError('pivots')
    Z,last=fold(Z,set(alias.values()))
    group={j:last[alias[OFFSET+j]] for j in M}
    sizes=Counter(group.values())
    print('done',p,len(Z),len(sizes),sum(prod(sizes[-i] for i in r) for r in Z),dict(w))
    return group,Z

if __name__=='__main__':
    for p,V,B,T,D in trials():
        U,F,M=encode(V,B,D)
        try:reduce0(p,U,F,T,M)
        except (ValueError,OverflowError) as e:print('failed',p,repr(e))

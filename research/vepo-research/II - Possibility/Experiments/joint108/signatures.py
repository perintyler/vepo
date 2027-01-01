from group import *
from guarded_reach import union,labels
from functools import reduce
from operator import and_
if __name__=='__main__':
    t=Groups("513")
    A=t.primary_reads
    H=sum(digit(i) for i,v in enumerate(A,1) if v==1)
    print('H',labels(H),'optional',[(i,labels(t.d.supports[v])) for i,v in enumerate(A,1) if v>1])
    print('E controls',labels(union(t.d.supports[v] for p in t.exceptions for v in p.values())))
    print('e',labels(union(p[1] for p in t.ob.values())),'d',labels(reduce(and_,(p[2] for p in t.ob.values()))))
    entries,sp=insert(t)
    for p,roots in group(t,entries[0]):
        print('team',len(roots),labels(p[1]),labels(p[2]))
    print('signatures')
    for (_,e,d),names in entries[0].items():
        print(len(names),labels(e),labels(d))
    print(t.d.visits)

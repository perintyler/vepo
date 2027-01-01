from structure import *
from trace_index import value
from shifts import shifts

def forced(d,v,M,z):
    if v<2:return v
    j,l,h=d.nodes[v]
    if digit(j)&M:return forced(d,h if digit(j)&z else l,M,z)
    return d.make(j,forced(d,l,M,z),forced(d,h,M,z))

def inspect(t):
    C,D,P,edges,pairs=analyze(t)
    M=C&D
    print(t.tag,'active',labels(M))
    for z in shifts(M):
        lost=sum(digit(i) for i,v in enumerate(t.primary_reads,1) if t.d.apply(v,forced(t.d,v,M,z))!=v)
        remain=union(b for p in t.exceptions for b,v in p.items() if forced(t.d,v,M,z))
        print(labels(z),'lost',labels(lost),'remain',labels(remain),'coupled',labels(remain&union(a|b for a,b in pairs)))
    print('visits',t.d.visits,len(t.d.nodes))
if __name__=='__main__':
    for tag in tags:inspect(Groups(tag))

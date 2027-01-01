from twins import *
from columns import collect
from itertools import combinations
def meet(d,vs):return reduce(d.apply,vs,1)
def either(d,vs):return reduce(lambda a,b:d.apply(a,b,True),vs,0)
def point(d,u):
    assert u
    x=0
    while u>1:
        i,l,h=d.nodes[u]
        if l:u=l
        else:x|=digit(i);u=h
    return x
M=digit(57)
def scope(t):
    d=t.d
    free,need,pair=calculate(t,M)
    C,D,P,edges,pairs=analyze(t)
    H=sum(digit(i) for i,v in enumerate(t.primary_reads,1) if v==1)
    R=H&~M&~union(d.supports[forced(d,v,M,M)] for v in t.primary_reads)
    table=collect(t)
    may={}
    for i,row in table.items():
        may[i]=either(d,t.exceptions[i].values())
    seen={b:either(d,(d.apply(may[i],row[b.bit_length()-1]) for i,row in table.items())) for b in bits(R)}
    return pair,need,seen,table
if __name__=='__main__':
    t=Groups('604')
    d=t.d
    pair,need,seen,table=scope(t)
    clash=meet(d,pair.values())
    print('pair',labels(sum(pair)),clash,point(d,clash) if clash else None)
    print('visible',[(b.bit_length(),u) for b,u in seen.items()])
    print('forced visible',labels(sum(b for b,u in seen.items() if d.apply(u,clash))))
    print('pairs',[(b.bit_length(),labels(d.supports[v])) for b,v in pair.items()])
    print('simultaneous',meet(d,[clash]+[u for u in seen.values() if u]))
    print('free iff',[(b.bit_length(),[j.bit_length() for j,v in need.items() if not d.apply(u,v)]) for b,u in seen.items() if u and any(not d.apply(u,v) for v in need.values())])
    print(t.d.visits,len(t.d.nodes),len(t.d.ops))

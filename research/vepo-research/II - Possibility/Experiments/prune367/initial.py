from context366 import data,exclude,Work,PLAN
from detour import HINTS,reduce_plan
from anchor358 import breadth
from refine350 import refine
from cuts340 import regions
def remove(P,omit):
    return [t for r in P if (t:=tuple(x for x in r if abs(x)not in omit))]
small=remove(PLAN,{204,220})
def prove(P,tag,L,R,w):
    try:B,C=reduce_plan(L,R,P)
    except ValueError:
        print('invalid',tag);return False
    wk=Work()
    seeds={frozenset(t)&B.keys()for t in HINTS}
    assert all(breadth(t,B)<=2 for t in seeds)
    A,F=refine(B,C,wk,2,set(B),seeds)
    w.charge('proof',wk['read'])
    parts=regions(A,C,w)if breadth(A,B)>2 else []
    ok=all(breadth(t,B)<=2 for t in parts)
    radius=None
    if ok:radius=max(m.bit_count()for m in exclude(R,[x for row in P for x in row],w))
    print('test',tag,len(B),len(C),len(F),len(A),breadth(A,B),[(len(p),breadth(p,B))for p in parts],ok,radius,wk['read'])
    return ok
if __name__=='__main__':
    V,C,rep,R,L=data()
    w=Work()
    assert prove(PLAN,'control',L,R,w)
    P=small if prove(small,'drop2',L,R,w)else PLAN
    for v in sorted(abs(x)for row in P for x in row):
        Q=remove(P,{v})
        if prove(Q,v,L,R,w):P=Q
    print("end",P,w)

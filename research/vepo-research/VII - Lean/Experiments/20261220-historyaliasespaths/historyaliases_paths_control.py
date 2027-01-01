"""Compare old optima with the shifted optimum, including repeated aliases."""
from historyaliases_roots_control import assignments,aliases
from historyacyclic_image_control import dags
from range_order_control import answer


def check(h,old,v,e):
    t=answer(h,old)
    q=answer(h+e,v)
    shift=sum(x in dict(e) for x in v)
    assert q==(None if t is None else (t[0]+shift,t[1]))
    return q,shift


def run(where,build=False):
    n=absent=0
    for h in dags():
        for old,v,e in assignments():
            q,_=check(h,old,v,e)
            absent+=int(q is None)
            n+=1
    u=[0,1,2,2]
    v,e=aliases(u,{0:0,1:1,2:1})
    q,t=check([(0,1)],[0,1,1,1],v,e)
    assert q==(3,1) and t==2 and len(e)==1
    print(n,"score comparisons,",absent,"absent, repeated alias shifts twice")

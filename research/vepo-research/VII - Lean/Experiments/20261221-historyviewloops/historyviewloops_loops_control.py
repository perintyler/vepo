"""Loops only retain the source and the marked acquisition."""
from historyviewindex_cuts_control import small,views


def overlay(t,u,d):
    seen=set(views(t,d))
    def steps(v):
        vs=[len(q) if (q,y) in seen else 0 for q,y in views(v,d)]
        return list(zip(vs,v,vs[1:]))
    old,new=steps(t),steps(u)
    return old,new,[(s,e,s) for s,e,_ in new if e[1]]


def run(where,build=False):
    ts=small()[0]
    count=0
    for d in range(3):
        for t in ts:
            for u in ts:
                old,new,loops=overlay(t,u,d)
                assert len(loops)==sum(h for _,h in u)
                assert all(y==0 or (x,e,y) in old for x,e,y in new)
                count+=1
    print(count,"graph projections")

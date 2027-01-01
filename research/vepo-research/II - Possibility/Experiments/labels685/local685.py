from labels685 import *
from unite677 import cached
from check674 import load
def sizes(a):
    fixed,M=cached()
    R=fixed|set(M[0])
    T=dict(load())[(16,0),5][0]
    return [R,T]
def reduce(a,V):
    return Pair(a.x,{r for r in a.B if scope(r)<=V},{r for r in a.F if scope(r)<=V},
                {i:q for i,q in a.D.items() if scope(q)<=V},[k for k in a.K if scope(k[1])<=V])
def local(t,V):
    a=t.a
    B={r for r in a.B if scope(r)<=V}
    F={r for r in a.F if scope(r)<=V}
    ids=sorted(i for i in t.U if scope(a.obs[i])<=V and scope(a.obs[i]))
    print('local',len(V),len(B),len(F),len(ids),sorted(t.seed-set(ids)))
    if t.seed-set(ids):return
    sub=Pair(a.x,B,F,{i:a.D[i] for i in a.D if i in ids},[a.K[i] for i in ids])
    print("plans",len(sub.plans),sum(q.count for q in sub.plans.values()),sub.w['states'],sorted(sub.plans)[:5])
    got={(c,frozenset(ids[k] for k in out^sub.input)) for c,group in sub.images().items() for out in group}
    print('exact',got==t.goal,sorted(got-t.goal,key=str)[:2])
if __name__=='__main__':
    t=task()
    for V in sizes(t.a):
        try:local(t,V)
        except OverflowError as e:print(repr(e))

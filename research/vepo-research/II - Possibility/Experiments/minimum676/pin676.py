from minimum676 import *
from check674 import load
def pin(a,prior):
    assert not a.bad(prior)
    needed=set(a.must)
    for i in sorted(prior-a.must):
        if a.bad(a.x.keys()-{i}):needed.add(i)
    return needed
def greedy(a,scope):
    S=set(scope)
    for i in sorted(scope-a.must):
        if not a.bad(S-{i}):S.remove(i)
    return S
if __name__=='__main__':
    prior=dict(load())[(16,0),5][0]
    g,B=anchor()
    solution=greedy(g,prior)
    print('greedy',len(solution),sorted(solution),dict(g.w))
    a,B=anchor()
    needed=pin(a,solution)
    print('required',len(needed),sorted(needed),dict(a.w))
    a.must=needed
    S,H,w=a.optimum(True)
    print("optimal",len(S),sorted(S),dict(a.w),dict(w))
    for h in H:print("rule",list(map(sorted,h)))

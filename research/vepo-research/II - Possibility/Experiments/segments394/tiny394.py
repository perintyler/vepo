from segments394 import *
from random import Random
from itertools import product
r=Random(394)
def reachable(F,a,b,w):
    best=10**9
    for bits in product([0,1],repeat=len(w)):
        allow={i for i,x in enumerate(bits,1)if x}
        todo=[a]
        for u in todo:
            for v in F:
                if v not in todo and len(v^u)<=2 and v^a<=(a^b)|allow:todo.append(v)
        if b in todo:best=min(best,sum(w[i]for i in allow))
    return best
def run():
    cases=0
    for j in range(8):
        V=list(range(1,6))
        R=[(-1,2,4),(-2,3,4),(-3,1,4)]+([(-4,5)]if j%2 else [])
        w={i:(2 if i==4 and j<4 else 1)for i in V}
        F=[{i for i in V if m>>(i-1)&1}for m in range(32)]
        F=[x for x in F if valid(x,R)]
        H=[frozenset([1,2,3])]
        a,b=(set(),{1,2,3})if j<4 else r.sample(F,2)
        k=reachable(F,a,b,w)
        for t in [k,k-1]:
            if t<0:continue
            status,_=solve(V,R,H,w,a,b,t,3)
            assert status==('sat'if t>=k else 'unsat')
            cases+=1
    print('agreed',cases)
run()

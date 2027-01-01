from context366 import data
from combine365 import *
from prune367 import small,remove,reduce_plan,refine,HINTS,regions
from isolate339 import encode as obs
from hybrid341 import hybrid
from visit_proof import components
def lift(A,B,C,rep):
    X,Y=[{i for i in rep if rep[i]in state}for state in (A,B)]
    assert valid(X,C)and valid(Y,C)
    print("pair",hex(sum(1<<v for v in X)),hex(sum(1<<v for v in Y)))
def force(L,R,C,rep):
    u,v=1616,1622
    assert (-u,v)in R and breadth({u,v},L)>2
    w=Work()
    gate=units(R,{-u,v},w)
    with Solver()as s:
        rows=[f'(declare-const x{i} Bool)'for i in sorted(L)]
        rows+=['(assert '+either(xlit(i,set(),0)for i in c)+')'for c in R]
        s.add('\n'.join(rows))
        for t in (122,-125):
            assert t in gate
            states=[]
            for sign in (-1,1):
                s.add('(push 1)\n(assert '+both(xlit(i,set(),0)for i in (sign*u,sign*v,-t))+')')
                status=s.check()
                print('gate',t,sign,status,s.used)
                if status=='sat':states.append(s.values(L,set())[0])
                s.add('(pop 1)')
            if len(states)==2:
                A,B=states
                assert {u,v}<=B-A and all((abs(t)in S)!=(t>0)for S in (A,B))
                lift(A,B,C,rep)

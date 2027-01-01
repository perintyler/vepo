"""Enumerate short traces by retaining all reachable pairs of state families."""
from historyresidence_budget_control import empty,step,shortest,product


def brute(src,dst,f):
    frontier={(empty,empty)}
    work=0
    for n in range(1,7):
        out=set()
        for u,v in frontier:
            for x,h in product([None,0,1,2],[False,True]):
                work+=1
                a=step(src,u,x,h)
                if not a:
                    continue
                b=step(dst,v,None if x is None else f[x],h)
                if not b:
                    return n,work
                out.add((a,b))
        frontier=out
    return None,work


def run(where,build=False):
    caps=[(3,4,(0,2,2)),(2,3,(1,2,1)),(1,0,(1,0,0)),(2,2,(1,1,1)),(0,0,(0,0,0))]
    count=work=0
    depths=set()
    for src,dst,f in product(caps,caps,product(range(3),repeat=3)):
        got,w=brute(src,dst,f)
        work+=w
        assert got==shortest(src,dst,f)
        depths.add(got)
        count+=1
    assert depths=={2,4,6,None} and work<1000000
    print(count,"models,",work,"transitions, first failures at 2, 4, 6 or none")

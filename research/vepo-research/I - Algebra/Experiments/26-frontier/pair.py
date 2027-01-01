from collections import Counter
from ancestor_color import Oracle
from optimistic import optimistic,dominated,invariant


def example(d):
    # 0=a,1=b,2=p,3=v,4,5=tips. No original reach from 5 to 3.
    g={i:[] for i in range(6)}
    def route(x,y,n):
        for _ in range(n-1):
            p=len(g)
            g[x].append(p)
            g[p]=[]
            x=p
        g[x].append(y)
    for v,profile in [(0,(1,6)),(1,(3,3)),(2,(4,d))]:
        for x,m in zip((4,5),profile):
            route(x,v,m)
    route(4,3,2)
    for x in list(g):
        if x not in [2,3]:
            route(x,2,5)
    return g


def main():
    solver=Oracle(100)
    try:
        for d in (4,3):
            g=example(d)
            old,new=optimistic(g,{2},[4,5])
            print('pending',d,'old',[old[i] for i in range(4)],'new',new)
            assert not dominated(3,new[3],old)
            stats=Counter()
            result=invariant(solver,g,{2},[4,5],stats)
            print('witness',result,dict(stats))
            assert bool(result)==(d==3)
    finally:
        solver.close()

if __name__=='__main__':
    main()

from mono import World,Oracle,distinguish,score,Kind
from collections import deque
from math import inf
from itertools import product,combinations

def replay(world,interface,witness):
    parents=world.parents.copy()
    colors=world.colors.copy()
    counter=max(parents)+100
    def add(links,color=0):
        nonlocal counter
        counter+=1
        parents[counter]=links
        colors[counter]=color
        return counter
    def extra(target,cost):
        for _ in range(cost):
            target=add((target,))
        return target
    rows,rival=witness
    if rival:
        common=add((),rival[1])
    word=[]
    for t,x,z in rows:
        for i in range(x):
            ends=[interface[t.i]]
            if t.j is not None:
                ends.append(extra(interface[t.j],t.fee+(z if i==0 else 0)))
            if rival:
                ends.append(extra(common,rival[0] if not word else 0))
            word.append(add(tuple(ends)))
    # Independent exact reachability by repeated edge relaxation.
    total={v:0 for v in parents}
    for w in word:
        costs={w:0}
        changed=True
        while changed:
            changed=False
            for v in list(costs):
                for u in parents[v]:
                    if costs.get(u,inf)>costs[v]+1:
                        costs[u]=costs[v]+1
                        changed=True
        total={v:x+costs[v] for v,x in total.items() if v in costs}
    if not total: return None
    return colors[min(total,key=lambda v:(total[v],v))]


def main():
    solver=Oracle(1000)
    def compare(a,b,I,expected=None):
        witness=distinguish(solver,a,b,I)
        if expected is not None:
            assert bool(witness)==expected,(a,b,I,witness)
        if witness is not None:
            assert replay(a,I,witness)!=replay(b,I,witness)
        return witness
    try:
        def fork(r,color):
            return World({0:(r,),2:(r,),r:()},{0:0,2:color,r:color})
        a,b=fork(-1,1),fork(1,1)
        print('monotone',compare(a,b,[0,2],True))
        compare(fork(-1,0),fork(1,0),[0,2],False)
        compare(a,b,[0],False)
        compare(a,World({0:(),2:()},{0:0,2:1}),[0,2],True)
        compare(a,World({0:(3,),3:(-1,),-1:(),2:(-1,)},{0:0,3:0,-1:1,2:1}),[0,2],True)
        compare(a,a,[0,2],False)
        # Force dropping one kind: competitor 1 ties exactly on row 0,
        # beats winner 0 on row 1. Competitor 2 missing on row 1 only.
        impossible={Kind(0):([1,1,0],[0]*3),Kind(1):([1,0,inf],[0]*3)}
        assert solver.cone(impossible,[0],[(0,1,False),(0,2,False)]) is None
        assert solver.work['prunes']
        print(dict(solver.work))
    finally:
        solver.close()
if __name__=='__main__':
    main()

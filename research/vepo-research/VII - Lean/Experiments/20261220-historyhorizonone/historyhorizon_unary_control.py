"""Force a five-class maximal comparison with two repeated old entry sites."""
from itertools import product
from historyhorizon_controls import execute
from historyboth_entry_control import view


def graphs():
    edges=[]
    fresh=5
    for dst,costs in [(2,[4,4]),(3,[7,2]),(4,[1,6])]:
        for src,cost in enumerate(costs):
            chain=[src,*range(fresh,fresh+cost-1),dst]
            fresh+=cost-1
            edges.extend(zip(chain,chain[1:]))
    return edges,edges[1:]


def run(where,build=False):
    w=[0,0,1,2,3,4]
    assert execute(where,f"#eval budget [{w}]")==["5"]
    hi,lo=graphs()
    changes=[]
    for a,b in product(range(7),repeat=2):
        if a+b<=6:
            q=[0]*a+[1]*b
            if view(hi,q)!=view(lo,q):
                changes.append((a,b))
    assert changes==[(2,3)]
    seen=full=0
    for sites in product([0,1],repeat=5):
        for old in product([False,True],repeat=5):
            named=[s for s,o in zip(sites,old) if o]
            if len(set(named))!=len(named):
                continue
            children=[(100+i,s) for i,s in enumerate(sites) if not old[i]]
            q=[sites[i] if old[i] else 100+i for i in w]
            a,b=view(hi+children,q),view(lo+children,q)
            assert a[0]==b[0] and a[1]==b[1]
            different=a[2]!=b[2]
            assert different==(not named and sites.count(0)==2)
            full+=int(different)
            seen+=1
    assert full==10
    print(seen,"direct unary schedules,",full,"distinctions, all used five fresh vertices")

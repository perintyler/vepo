"""Independent exhaustive ranks and essential probes for small comparator grids."""
from itertools import product
from profile_control import rank

def check(levels):
    states=list(product(*(range(m) for m in levels)))
    supports={y:frozenset(x for x in states if all(
        a+b<m for a,b,m in zip(x,y,levels,strict=True))) for y in states}
    assert rank(supports.values(),states)==len(states)
    axes={y for y in states if sum(v>0 for v in y)==1}
    def covers(queries):
        return len({tuple(x in supports[y] for y in queries) for x in states})==len(states)
    assert covers(axes)
    assert axes=={y for y in states if not covers(set(states)-{y})}
    assert len(axes)==sum(m-1 for m in levels)
    assert rank([supports[y] for y in axes]+[frozenset(states)],states)==1+len(axes)
    return len(states)**2

if __name__=="__main__":
    cases=[s for d in range(3) for s in product(range(1,6),repeat=d)]
    cases+=[(2,3,4),(1,3,1),(2,2,2,2)]
    total=sum(map(check,cases))
    assert total<1000000
    points=[(i,i) for i in range(4)]
    masks=[{p for p in points if p[0]+x<4 and p[1]+y<4}
           for x,y in product(range(4),repeat=2)]
    assert rank(masks,points)==4
    print("grids",len(cases),"cells",total,"diagonal rank",rank(masks,points))

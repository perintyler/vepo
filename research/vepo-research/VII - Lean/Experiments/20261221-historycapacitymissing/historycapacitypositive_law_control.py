"""All bounded test signatures compared to the restricted criterion."""
from historycapacity_systems_control import profile,cases,accepted,product


def maximum(a):
    return max(map(len,a),default=0)


def restricted(a,c,m,b):
    return a is None or (c is not None and maximum(a)>=maximum(c)
        and all(b*len(row)<=m or any(row<=s for s in a) for row in c))


def run(where,build=False):
    ps=list(map(profile,cases()))
    count=0
    for m,b in product(range(5),range(4)):
        ok=set(product(range(len(ps)),repeat=2))
        for slots,size,w in product(range(3),range(m,max(m,2*b)+1),product(range(b+1),repeat=2)):
            seen=accepted((slots,size,w))
            ok={(i,j) for i,j in ok if not seen[i] or seen[j]}
        assert ok=={(i,j) for i,j in product(range(len(ps)),repeat=2)
                    if restricted(ps[i],ps[j],m,b)}
        count+=len(ps)**2
    print(count,"bounded directed comparisons")

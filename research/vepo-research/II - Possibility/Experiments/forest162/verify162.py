from reverse162 import *
def check(d,N):
    C=10*d
    # Exhaust all cuts of one component at sample mixtures, compare to the row-box model.
    for i in range(d-1):
        u=[delta(d,N,i,j) for j in range(d)]
        weights=[[((C+1)*N+s*x) for x in u] for s in (1,-1)]
        for j in range(d):
            for a,_ in split(2*N,0):weights.append([a*(h==j) for h in range(d)])
        seen=set()
        for sides in product((-1,1),repeat=len(weights)-2):
            x=tuple(sum(s*a for s,a in zip(sides,col))//2 for col in zip(*weights[2:]))
            seen.add(x)
        assert seen==set(product(range(-N,N+1),repeat=d))
        for p in [tuple(range(1,d+1)),tuple([1]*d)]+[tuple(int(i==h) for i in range(d)) for h in range(d)]:
            def dot(x):return sum(a*b for a,b in zip(p,x))
            model=(C+2)*N*sum(p)+min(abs(dot(u)+dot(x)) for x in seen)
            costs=list(map(dot,weights))
            oracle=min(max(v,sum(costs)-v) for v in (sum(a*b for a,b in zip(s,costs)) for s in product([0,1],repeat=len(costs))))
            assert oracle==model
    print(d,N,len(seen),len(weights))
for d,N in [(3,1),(3,2),(3,3),(4,1)]:check(d,N)

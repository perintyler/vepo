from envelope158 import *
from random import Random
def points(labels):
    # Independent affine line intersections in two coordinates.
    out=set()
    for B in labels:
        L={(1,0,0),(0,1,0),(1,1,1)}
        for (a,b,c),(d,e,f) in combinations(B,2):
            L.add((a-d-c+f,b-e-c+f,f-c))
        for (a,b,c),(d,e,f) in combinations(L,2):
            det=a*e-b*d
            if not det:continue
            x,y=Fraction(c*e-b*f,det),Fraction(a*f-d*c,det)
            if x>=0 and y>=0 and x+y<=1:out.add((x,y,1-x-y))
    return out
def check(L):
    w=Work()
    v,p,A=opt(L,w)
    grid=points(L)
    assert sum(map(len,L))*len(grid)<=40000000
    def cost(q,B):return max(dot(q,b) for b in B)
    oracle={q:min(cost(q,B) for B in L) for q in grid}
    def loss(B):return max(cost(q,B)-oracle[q] for q in grid)
    assert v==loss(A)==min(map(loss,L))
    return v,p,A
def graph(n,W):
    arcs=list(permutations(bits((1<<n)-1),2))
    return [Problem([a for (a,b),v in zip(arcs,row) for _ in range(v)],[a|b for (a,b),v in zip(arcs,row) for _ in range(v)],n,{1<<j:0 for j in range(n)}) for row in W]
def brute(G):
    L=solve_paths(G,Work())
    counts=Counter()
    for q in permutations(bits(G[0].U)):
        F=tuple(front(G,q))
        assert any(all(any(all(x<=y for x,y in zip(v,z)) for z in F) for v in B) for B in L)
        counts[F]+=1
    assert set(L)<=set(counts)
    value,_,_=check(L)
    return counts.total(),len(L),value
def run():
    V=[(5,5,10,5,1,6),(5,5,6,5,1,10)]
    G=graph(3,V+[V[0]])
    assert brute(G)[2]==1
    assert check([((1,0,0),(0,1,0)),((1,1,0),)])[0]==0
    rng=Random(15801)
    outcomes=[]
    for trial in range(40):
        n=3+trial%4
        outcomes.append(brute(graph(n,[[rng.randrange(5) for _ in range(n*(n-1))] for i in range(3)])))
    print('tiny',sum(x for x,y,z in outcomes),max(y for x,y,z in outcomes),sum(z.denominator>1 for x,y,z in outcomes))
    files={t:f for t,f,_ in corpus()}
    W=json.loads((E/'weights.json').read_bytes())
    for t,G,r,P,opts in instances():
        if t not in ['126','216']:continue
        L=solve_paths(G,Work())
        v,p,A=check(L)
        groups=Groups(r['paths'],r['rules'])
        f=files[t]
        for h,Wt in zip(G,[[1]*len(f.a),W[t+'-client'],W[t+'-log']]):
            a,b=[[m for m,vv in zip(rr,Wt,strict=True) for _ in range(vv)] for rr in (f.a,f.b)]
            for q in L.values():groups.realize([i.bit_length()-1 for i in q],a,b,curve(h,q))
        def val(B):return max(dot(p,b) for b in B)
        B=min(L,key=val)
        print(t,v,p,A,val(A),B,val(B))
if __name__=='__main__':run()

from verify598 import *
w=Work()
T=[[(1,),(2,)],[(1,)]]
assert checked([],T,[-2],[0],(),w)
assert not checked([],T,[-2],[1],(),w)
T=[[(1,)],[(2,)],[(1,),(3,)]]
C=[(s,a,-j) for s,j in [(1627,1),(-1627,2)] for a in [4,-4]]
assert not checked(C,T,[],[0,1],(),w)
assert checked(C,T,[],[0,1],(1627,),w)
rows=C+[r+(pay+i,) for i,G in enumerate(T) for r in G]
V,L,J,A=cut(rows,C,T,set(),set(),w)
for q in product(*A):assert checked(C,T,L,list(q),V,w)
print('adversary',V,L,J,A)
r=Random(598)
for _ in range(100):
    d=Diagram(6)
    Q=Counter()
    for j in range(10):
        k=r.randrange(64)
        m=r.randrange(64)&k
        u=d.cube(k,m)
        a=r.randint(-9,9)
        Q[u]+=a
        if r.random()<0.95:
            t=d.literal(r.randint(1,6))
            Q[d.apply(u,t)]-=a
            Q[d.apply(u,negate(d)(t))]-=a
    assert zero(d,Q,w)==all(sum(v*a for v,a in zip(values(d,Q,x),Q.values()))==0 for x in range(64))
print('identity',dict(w))

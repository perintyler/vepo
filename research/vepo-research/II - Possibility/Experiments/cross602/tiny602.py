from map602 import *
rng=Random(602)
w=Work()
for _ in range(130):
    dag=Diagram(7)
    Q=Counter()
    for j in range(13):
        mask=rng.randrange(1,128)
        Q[dag.cube(mask,rng.randrange(128)&mask)]+=rng.randrange(-6,7)
    V=[direct(dag,Q,x) for x in range(128)]
    E,G,A=relations(dag,Q,w)
    for i,j in combinations(range(7),2):
        def test(x):
            return V[x|(1<<i)|(1<<j)]+V[x]!=V[x|(1<<i)]+V[x|(1<<j)]
        assert ((i,j) in E)==test(0)
        assert (i in A[j])==any(test(x) for x in range(128))
    for k in range(1,7):
        a,z=projected(dag,Q,k,w)
        actual=len({tuple(V[p|(s<<k)]-V[p] for s in range(1<<(7-k))) for p in range(1<<k)})
        assert z<=actual<=a
print('tiny',dict(w))
dag=Diagram(4)
Q={dag.cube(7,5):1,dag.cube(11,10):1,dag.literal(1):1,dag.literal(2):1}
E,G,A=relations(dag,Q,w)
assert (0,2) in E and (1,3) in E and (1,2) not in E and (0,3) not in E
assert 1 in A[2] and 0 in A[3]
assert projected(dag,Q,2,w)[1]==3
print('adversary',E,projected(dag,Q,2,w))

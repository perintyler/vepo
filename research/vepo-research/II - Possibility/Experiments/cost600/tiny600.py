from opt600 import *
rng=Random(600)
w=Work()
for _ in range(70):
    n=6
    dag=Diagram(n)
    Q=Counter()
    for i in range(10):
        k=rng.randrange(1,64)
        Q[dag.cube(k,k&rng.randrange(64))]+=rng.choice([-8,-5,-1,1,3,7])
    Q={u:a for u,a in Q.items() if a}
    roots=compile_all(dag,Q,w)
    for x in range(64):
        y=0
        for O,N,z,v in roots:
            y+=z
            while v:
                i,l,h,d=N[v]
                if x>>O[i-1]&1:
                    y+=d
                    v=h
                else:v=l
        assert y==direct(dag,Q,x)
    for _ in range(12):
        M=rng.randrange(64)
        r=[rng.randrange(8) for i in range(6)]
        v,x=optimize(roots,r,M,w)
        def val(y):return direct(dag,Q,y)-sum(r[i] for i in bits(y))
        assert x&M==M and v==val(x)==min(val(y) for y in range(64) if y&M==M)
        assert v==baseline(dag,Q,r,M,Work())
print('exhaustive',70*64,70*12,dict(w))
n=12
dag=Diagram(2*n)
Q={dag.apply(dag.literal(i+1),dag.literal(n+i+1)):1 for i in range(n)}
a=Layer(dag,Work())
a.build(Q)
print('separated',len(a.nodes),dict(a.w))
assert a.w['width']==1<<n
w=Work()
compile_all(dag,Q,w)
print('product',dict(w))
assert w['unique']==2*n

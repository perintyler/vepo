from fixed533 import *
from itertools import product
rng=Random(533)
w=Work()
tot=0
for trial in range(500):
    n=rng.randrange(1,9)
    S=set(range(1,n+1))
    d=Diagram(n)
    V={1:1}
    A={1:T}
    O=set(S)
    G=[]
    # Self-revealing star with multiple possible always-observed controls.
    top=rng.randrange(1,n+1)
    for j in range(2,n+1):
        a=T if j<=top else rng.choice([-1,1])*rng.randint(1,top)
        A[j]=a
        V[j]=1 if a==T else d.literal(a)
    F=[tuple(rng.choice([-1,1])*i for i in rng.sample(sorted(S),rng.randint(1,min(n,4)))) for _ in range(rng.randrange(16))]
    steps,live=plan(S,F,d,V,w,True)
    rows=conditions(d,V,steps)
    expected=set()
    for x in product([False,True],repeat=n):
        X=dict(zip(sorted(S),x))
        if all(holds(c,X) for c in F):
            expected.add(tuple((i,X[i]) for i in sorted(S) if i in live or read(d,V[i],X)))
    for lim in (0,50):
        U,R=encode(O,A,F,rows,lim)
        z=0
        r=reduce(R,(),w)
        if r is not None:
            fixed,C=r
            L=U-fixed
            order,_=min_fill(graph(L,C),w)
            z=compile_index(L,C,order,w)[0]
        assert len(expected)==z
    tot+=len(expected)
print(tot,dict(w))

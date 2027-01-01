from fix595 import *
from io import StringIO
from contextlib import redirect_stdout
rng=Random(595)
w=Work()
with redirect_stdout(StringIO()):
    for t in range(180):
        n=7
        dag=Diagram(n)
        masks=[]
        B={}
        for j in range(5):
            V=[rng.randrange(128) for i in range(rng.randrange(9))]
            masks.append(V)
            u=0
            for x in V:
                u=dag.apply(u,dag.cube(x,x),True)
            B[j]=u
        M=clauses(dag,B)
        S=remove(M,w)
        g=joint(dag,B)
        size,c,X=delete(dag,g)
        N=set()
        for x in range(128):
            ok=True
            for j,V in enumerate(masks):
                w.charge('truth',1)
                assert all(x&y for y in M[j])==any(x&z==z for z in V)
                Q=[v for v in V if not v&x]
                if any(not any(z.bit_count()<=1 and v&z==z for z in Q) for v in Q):ok=False
            if ok:N.add(x)
        assert S in N and X in N
        assert min(map(int.bit_count,N))==S.bit_count()==size
        assert c==sum(v.bit_count()==size for v in N)
print('checked',dict(w))
n=64
D=Diagram(n*2)
u=0
for i in reversed(range(n)):
    u=D.apply(u,D.apply(D.literal(i*2+1),D.literal(i*2+2)),True)
T,B=compact(D,{0:u},True)
assert spectrum(T,B,Work())[0]==(0,)*n+(1<<n,)
print('dual exponential',len(T.nodes),1<<n)

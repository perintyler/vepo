from joint541 import *
from random import Random
rng=Random(541)
def test(n,C,w):
    o=list(range(1,n+1))
    rng.shuffle(o)
    worlds=[x for x in product([False,True],repeat=n) if all(any(x[abs(i)-1]==(i>0) for i in c) for c in C)]
    I=compile_index(set(o),C,o,w)
    assert I[0]==len(worlds)
    if not worlds:return 0
    bags,_=tree(C,o,w)
    Q={tuple(sorted((o[i],o[h]))) for i,S in enumerate(bags) for h in S if h!=i}
    z=joints(C,o,I,w,Q)
    for a,b in Q:
        assert z[a,b]==sum(x[a-1] and x[b-1] for x in worlds)
    for (a,b),(x,y) in zero(Q,C).items():
        assert z[a,b]==with_zero(z[a],z[b],len(worlds),x,y)
    return len(Q)
w=Work()
assert test(5,[],w)==0
assert test(3,[(1,2),(-1,-2)],w)==1
# All assignments legal under the forced third variable, despite formal pair scopes.
assert test(3,[(1,2,3),(3,)],w)==3
count=0
for _ in range(600):
    n=rng.randint(1,8)
    C=[tuple(rng.choice([-1,1])*j for j in rng.sample(range(1,n+1),rng.randint(1,min(4,n)))) for _ in range(rng.randrange(16))]
    count+=test(n,C,w)
print('tiny',count,dict(w))
N,M,L=load()
T,Z=read_terms()
Q=scopes(T)-{tuple(map(abs,c)) for c in Z}
j,p,P,R,o=list(intervals(L))[-1]
K={v for v in Q if not set(map(abs,P)).intersection(v)}
w,u=Work(),Work()
I=compile_index(set(o),R,o,w)
z=joints(R,o,I,u,K)
v=Work()
for a,b in sorted(K):
    J=compile_index(set(o),list(R)+[(a,),(b,)],o,v)
    assert J[0]==z[a,b]
    del J
print('direct',len(K),v['apply'],w['apply'],u['apply'],u['divide'],u['sum'],u['cells'])

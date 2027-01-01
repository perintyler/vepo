from split333 import *
from random import Random
def prove(D,T,L,H,on,off):
    assert H<=D and max(files(H,L),files(D-H,L))<=8
    assert not on&off
    for A,B in T:
        assert A&H or not B&H or A&off or B&(on-H)
_,_,_,V,C,L=data()
p,q=plans(V,C,L)
t={x:j for j,D in enumerate(p)for x in D}
for i,D in enumerate(p):
    if files(D,L)<=8:continue
    T=ties(D,t,i,C)
    if 1425 in D:
        prove(D,T,L,{1550,1426},{1425},set())
        prove(D,T,L,{1587},set(),{1425})
    else:prove(D,T,L,{2022},set(),set())
    print("proved",i)
rng=Random(333);n=0;bad=0
for j in range(100):
    V=set(range(1,4+j%4))
    C=[]
    for _ in range(j%9):
        G=rng.sample(sorted(V),rng.randint(2,len(V)))
        a=rng.randint(1,len(G)-1)
        C.append(tuple([-x for x in G[:a]]+G[a:]))
    L={x:{x}for x in V}
    P=policy(V,sides(C,False),L,len(V),Work())[0][::-1]
    t={x:j for j,D in enumerate(P)for x in D}
    def valid(S):return all(any((abs(i)in S)==(i>0)for i in c)for c in C)
    for m in range(1<<len(V)):
        X={i for i in V if (m>>(i-1))&1}
        if not valid(X):continue
        S=set()
        for i,D in enumerate(P):
            T=ties(D,t,i,C)
            Y=X&D
            for k in range(len(Y)+1):
                for e in combinations(Y,k):
                    E=set(e)
                    if legal(Y,E,T):
                        assert valid(S|E)
                        n+=1
                    elif not valid(S|E):bad+=1
            S|=Y
print("valid",n,"unsafe rejected",bad)

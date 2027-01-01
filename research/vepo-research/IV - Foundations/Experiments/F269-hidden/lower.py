from math import comb,log2
from itertools import product
from collections import Counter
sizes=[(3,L) for L in range(1,9)]+[(5,L) for L in range(1,5)]
reserve=sum(34*comb(m+L,m) for m,L in sizes)+8
assert reserve<=32000
print('reserve',reserve)
count=0
for m,L in sizes:
    H=(2*m+6)*L+4
    w=m+2
    overlap=Counter()
    parities=set()
    for a in product(range(L+1),repeat=m):
        if sum(a)>L:continue
        count+=34
        assert count<=reserve
        depth=[0]*m
        word=[]
        def plain(extra=None):
            for i in range(m):
                for _ in range(1+2*(extra==i)):
                    word.append((i,depth[i]));depth[i]+=1
        for _ in range(L):plain()
        for block in [[i for i in range(m) for _ in range(a[i])]+[None]*(L-sum(a)),
                      [i for i in range(m) for _ in range(L-a[i])]+[None]*sum(a)]:
            for x in block:plain();plain(x)
            if len(word)<=m*3*L+2*L:
                plain()
                j=len(word)
                assert depth==[3*L+1+2*v for v in a]
                plain();plain();plain()
        for _ in range(L):plain()
        assert depth==[H]*m
        second=list(word)
        second[j],second[j+2]=word[j+2],word[j]
        def edges(q):
            pos={x:i for i,x in enumerate(q)}
            parities.add(frozenset(q[::2]))
            for i in range(m):
                for k in range(H-1):
                    assert pos[i,k+1]-pos[i,k] in range(1,w+1,2)
            return {(x,y) for d in range(1,w+1,2) for x,y in zip(q,q[d:])}
        E,F=edges(word),edges(second)
        for mask in range(32):
            S=frozenset(word[:j-1]+[x for i,x in enumerate(word[j-1:j+4]) if mask>>i&1])
            def answers(G):return {(x,y) for x,y in G if x not in S and y in S} or {None}
            if answers(E).isdisjoint(answers(F)):overlap[S]+=1
    assert len(parities)==1 and 0<max(overlap.values())<=3**m
    print('local',m,L,m*H,comb(m+L,m),len(overlap),max(overlap.values()))
for m in (3,5):
    for L in (32,128,512,2048):
        count+=1
        H=(2*m+6)*L+4;N=m*H
        b=(L-m)//2
        print('log2 union',m,L,round(m*log2(N)+m*log2(H+1)-2*log2(comb(N//2,b)),1))
print(count)

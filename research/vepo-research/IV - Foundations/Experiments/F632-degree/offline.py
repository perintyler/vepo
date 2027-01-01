from itertools import combinations
from collections import Counter
units=10000+1024*(10*6+26*4+20)+4*26*10*(3*5+2*3+10)+sum(2*(4*d+2)**2 for d in range(1,10))
assert units<=750000
n=5
E=list(combinations(range(n),2))
stars=[sum(1<<j for j,e in enumerate(E) if i in e) for i in range(n)]
clean=[sum(1<<j for j,(i,k) in enumerate(E) if i<a<=k) for a in range(1,n)]
errors=[x for x in range(1<<len(E)) if all((x&s).bit_count()<=1 for s in stars)]
assert len(errors)==26
dist=Counter()
rival=[]
for g in range(1<<len(E)):
    boundaries=[(a^b)&g for a,b in combinations(clean,2)]
    predicted=all(any((q&s).bit_count()>=3 for s in stars) for q in boundaries)
    possible=[{(y^x)&g for x in errors} for y in clean]
    assert predicted==all(not a&b for a,b in combinations(possible,2))
    dist[g.bit_count(),predicted]+=1
    if all(q.bit_count()>=3 for q in boundaries) and not predicted:rival.append(g)
print("identifying",sorted((h,c) for (h,b),c in dist.items() if b))
print("total-count failure",len(rival),[e for j,e in enumerate(E) if min(rival)>>j&1])
def decode(A,word):
    root=A[0]
    def vote(ballots):return int(2*sum(ballots)>len(ballots))
    def read(i,j):
        if i==j:return 0
        return word[E.index(tuple(sorted((i,j))))]
    v=[0]*n
    for a in A:
        v[a]=vote([read(a,i)^read(i,root) for i in range(n)])
    for i in range(n):
        if i not in A:v[i]=vote([read(i,a)^v[a] for a in A])
    return sum((v[i]^v[j])<<k for k,(i,j) in enumerate(E))
for A in combinations(range(n),3):
    for x in errors:
        for y in clean:
            assert decode(A,[(x^y)>>j&1 if i in A or k in A else None for j,(i,k) in enumerate(E)])==y
print("decoded",10*26*4,"units",units)

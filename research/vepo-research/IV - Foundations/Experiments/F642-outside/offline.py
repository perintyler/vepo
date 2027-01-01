from itertools import product,combinations_with_replacement as lists
from math import comb
units=30000+125*(512*9+60)+sum((k+j+3)*comb(k+j+k//2,k//2) for k in (5,7,9) for j in range(5))
assert units<=750000,units
def tree(word):
    remaining=set(range(len(word)+2))
    edges=[]
    for i,x in enumerate(word):
        leaf=min(remaining-set(word[i:]))
        edges.append((leaf,x))
        remaining.remove(leaf)
    return edges+[tuple(sorted(remaining))]
def check(word):
    k=5
    G=[0]*9
    for a,b in tree(word)+[(a,b) for b in range(5,9) for a in range(b)]:
        G[a]|=1<<b
        G[b]|=1<<a
    assert G[5].bit_count()==2*k-2
    for s in range(1,511):
        assert any((row&(~s if s>>i&1 else s)).bit_count()>=k for i,row in enumerate(G))
    assert all((row&~31).bit_count()==k-1 for row in G[:5])
for word in product(range(5),repeat=3):check(word)
print("sharp joins",125)
for k in (5,7,9):
    s=k//2
    w=[0]*(k+2)
    w[s]=1
    for i in range(s-1,-1,-1):w[i]=1+k*w[i+1]
    exceptions=0
    for j in range(5):
        for inc in lists([*range(1,s+1),k+1],k+j):
            if sum(inc[:j+1])<k-1:continue
            cost=sum(inc[:j])
            credit=0
            for p,x in enumerate(inc):
                y=1+cost+(inc[j]-x if p<j else 0)
                credit+=w[x]-w[min(y,k+1)]
            slack=1-(1-j)*w[0]-credit
            if slack<0:
                assert j==1 and inc[0]==inc[1]==s and slack>=-k
                exceptions+=1
            if j>=3:assert slack>=k*sum(x>1 for x in inc)
    print(k,"possible exceptions",exceptions)
print("units",units)

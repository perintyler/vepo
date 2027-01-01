from itertools import combinations,product
from math import comb
def run(n):
    E=list(combinations(range(n),2))
    B={p:1<<j for j,p in enumerate(E)}
    def yes(x,i,j):return int(bool(B[i,j]&x))
    ideals=[sum(B[i,j] for i,j in E if i<=k<j) for k in range(n-1)]
    table=[]
    for x in range(1<<len(E)):
        violations=[]
        if not yes(x,0,n-1):violations.append(1|(1<<(n-1)))
        anchor=[0]*n
        for i,j,k in combinations(range(n),3):
            if yes(x,i,j)+yes(x,j,k)!=yes(x,i,k):
                violations.append((1<<i)|(1<<j)|(1<<k))
                anchor[i]|=B[j,k]
        valid=0
        anchored=0
        for s in range(1<<n):
            a=(s&-s).bit_length()-1
            direct=(x&edges[s]) in allowed[s]
            triple=not any(v&s==v for v in violations)
            cover=not anchor[a]&edges[s] and not (a==0 and s>>(n-1) and not yes(x,0,n-1))
            assert direct==triple==cover
            valid|=int(direct)<<s
            anchored|=int(cover)<<s
        table.append((valid,anchored))
    print(n,len(table),"patterns",len(set(table)))
    if n==4:
        for (u,a),(v,b) in product(table,repeat=2):
            assert u&v==a&b
units=sum((1<<comb(n,2))*((1<<n)*(comb(n,3)+4)+comb(n,3)*4)+10000 for n in (3,4,5))+4096
assert units<=750000
for n in (3,4,5):
    E=list(combinations(range(n),2))
    edges=[sum(1<<t for t,(i,j) in enumerate(E) if (s>>i&1) and (s>>j&1)) for s in range(1<<n)]
    allowed=[{sum(1<<t for t,(i,j) in enumerate(E) if i<=k<j)&m for k in range(n-1)} for m in edges]
    run(n)
print("units",units)

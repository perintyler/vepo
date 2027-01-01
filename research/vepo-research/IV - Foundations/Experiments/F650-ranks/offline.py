from itertools import permutations,product
from math import factorial as fact,comb
from collections import Counter
units=sum(t*(n**3*3+fact(n)*n+5*n*n) for n,t in enumerate((0,1,4,64,96)) if n)+2*37**3*4
assert units<=750000
def hist(y):
    n=len(y)-1
    dp=[[0]*n for _ in y]
    dp[0][0]=1
    for j in range(1,n+1):
        if y[j].bit_count()!=j:continue
        for i in range(j):
            if y[i]&y[j]!=y[i]:continue
            for k in range(i+1):
                dp[j][k+(j<n)]+=dp[i][k]*fact(j-i)
    return tuple(sum((-1)**(k-j)*comb(k,j)*dp[n][k] for k in range(j,n)) for j in reversed(range(n)))
def chain(p):
    x=[0]
    for u in p:x.append(x[-1]|1<<u)
    return tuple(x)
for n in range(1,5):
    U=range(1<<n)
    truths=[chain(p) for p in permutations(range(n))]
    T=Counter()
    for rows in product(*[[u for u in U if n<4 or u.bit_count()==i] for i in range(1,n)]):
        y=(0,*rows,(1<<n)-1)
        h=hist(y)
        counts=Counter(sum(a!=b for a,b in zip(y,x)) for x in truths)
        assert h==tuple(counts[i] for i in range(n))
        T[sum(h[:2])]+=1
    print(n,sum(T.values()),"f1",sorted(T.items()))
n=37
x=chain(range(n))
for y in (x,x[:17]+x[18:19]+x[18:]):
    h=hist(y)
    print("37",h[:6])
    assert sum(h)==fact(n)
    assert h[:2]==((1,36) if x==y else (0,2))
print("units",units)

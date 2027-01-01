from fractions import Fraction as Q
from math import isqrt
from random import Random
from unittest.mock import patch
import erasure as impl

used=0
def reserve(n):
    global used
    assert used+n<=2000000
    used+=n

def funcs(m,y=()):
    x=len(y)
    if x==1<<m:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(m) if x>>j&1):
        yield from funcs(m,y+(0,))
    yield from funcs(m,y+(1,))

def solve(A):
    for t,row in enumerate(A):
        z=row[t]
        assert z
        A[t]=[x/z for x in row]
        for i,other in enumerate(A):
            if i!=t and other[t]:
                A[i]=[a-other[t]*b for a,b in zip(other,A[t])]
    return [row[-1] for row in A]

for m in range(1,5):
    N=1<<m
    s=1+isqrt(m-1)
    tickets=10*s*s+5*s*m
    count=0
    bits=tuple(1<<i for i in range(m))
    for g in funcs(m):
        count+=1
        reserve(N*(3*tickets+N+4*(m+1)))
        matrix=[]
        for x in range(N):
            row=[Q(0)]*(N+1)
            row[x]=Q(tickets)
            for i in range(tickets):
                r=impl._step(m,s,bits,x,g.__getitem__,i)
                if type(r)==int:
                    row[r]-=1
                else:
                    assert abs(r)<=1
                    row[-1]+=r
            assert sum(row[:-1])>=6*s*s
            matrix.append(row)
        u=solve(matrix)
        assert max(map(abs,u))<=1
        # Replace one transition with its exact eventual reward, only for
        # averaging over erased identities. The sampler is linear in this value.
        with patch.object(impl,"_step",lambda m,s,bits,x,g,ticket:u[x]):
            for x in range(N):
                answers=[impl._sample(m,s,bits,x&~a,a,g.__getitem__,lambda:0) for a in (0,)+bits]
                assert sum(answers)==(m+1)*g[x]
    print(m,count)
print("exact units",used)
reserve(310000)
rand=Random(322)
n=128
# Every outcome mask independently generated from a fixed family of 4
# patterns with true active edge through bit 0 possible on two.
E=(3,5,24)
patterns=(2,4,8,24)
rows=[]
for i in range(4096):
    x=rand.choice(patterns)
    j=rand.randrange(n)
    rows.append((j,x&~(1<<j)))
out=impl.estimate(n,E,tuple(rows),0,rng=Random(1322),limit=90000)
assert out.proposals+out.evaluations+len(rows)<310000
print("sparse",float(out.mean),float(out.second_moment),out.proposals,out.evaluations)
assert abs(out.mean-Q(1,2))<Q(1,8)
# AND of two, complete x=2. Naive zero fill of missing 1 costs half.
assert [int(bool(x&2)) for x in [2,0]]==[1,0]
print("units",used)


from prepare import *
from functools import lru_cache
n,r,*_=realset()
up=[1<<k for k in range(n)]
for a,b in r: up[-a-1]|=1<<(b-1)
for k in range(n):
    for i in range(n):
        if up[i]>>k&1: up[i]|=up[k]
down=[sum(1<<i for i in range(n) if up[i]>>k&1) for k in range(n)]

def members(bits):
    while bits:
        yield (bits&-bits).bit_length()-1
        bits&=bits-1

calls=0
@lru_cache(maxsize=100000)
def solve(left,right):
    global calls
    calls+=1
    assert calls<=1000000
    if not left or not right: return 0
    i=max(members(left),key=lambda k:(up[k]&right).bit_count())
    j=max(members(right),key=lambda k:(down[k]&left).bit_count())
    if not up[i]&right: return min(left.bit_count(),right.bit_count())
    # Conflict path i→j' forbids keeping i and excluding j' together.
    j=next(members(up[i]&right)) if up[i]&right&-right else max(members(up[i]&right),key=lambda k:(down[k]&left).bit_count())
    return max(solve(left^(1<<i),right),solve(left,right^(1<<j)))

def audit(path):
    seen=0
    for row in list(csv.reader(open(path)))[1:]:
        i,j,v=map(int,row[:3])
        assert solve(down[i-1],up[j-1])==v
        seen+=1
    print('verified',seen,solve.cache_info())
if __name__=='__main__': audit('result.csv')

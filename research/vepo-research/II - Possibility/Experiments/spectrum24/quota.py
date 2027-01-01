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
def probe(*args):
    global calls
    if calls>=1_000_000: raise OverflowError
    calls+=1
    return feasible(*args)

@lru_cache(maxsize=100000)
def feasible(left,right,a,b):
    if left.bit_count()<a or right.bit_count()<b: return False
    if not a or not b: return True
    if left.bit_count()-a<=right.bit_count()-b:
        i=max(members(left),key=lambda k:(up[k]&right).bit_count())
        if not up[i]&right: return True
        rest=left^(1<<i)
        return probe(rest,right,a,b) or probe(rest,right&~up[i],a-1,b)
    j=max(members(right),key=lambda k:(down[k]&left).bit_count())
    if not down[j]&left: return True
    rest=right^(1<<j)
    return probe(left,rest,a,b) or probe(left&~down[j],rest,a,b-1)

def solve(x,y):
    lo=0
    hi=min(x.bit_count(),y.bit_count())+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if probe(x,y,mid,mid): lo=mid
        else: hi=mid
    return lo

if __name__=='__main__':
    rows=list(csv.reader(open('result.csv')))[1:]
    for row in rows:
        i,j,v=map(int,row[:3])
        assert solve(down[i-1],up[j-1])==v
    print('verified',len(rows),calls,feasible.cache_info())

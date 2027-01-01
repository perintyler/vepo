from input import *
from functools import lru_cache
from progress import _bits
from lanes import balance
n=len(d);full=(1<<n)-1
chains=[]
for i in range(n):
    chains.append(max((chains[j] for j in _bits(d[i]^(1<<i))),key=len,default=[])+[i])
A=max(chains,key=len)
g=graph(range(n))
@lru_cache(50000)
def count(s):
    if not s:return 1
    b=s&-s
    return count(s^b)+count(s&g[b.bit_length()-1])
def inspect(a):
    fibers=[]
    for t in range(len(a)+1):
        lo=d[a[t-1]] if t else 0
        hi=sum(1<<i for i in range(n) if t==len(a) or not d[i]>>a[t]&1)
        fibers.append(hi^lo)
    print(len(a),max(s.bit_count() for s in fibers),max(map(count,fibers)),sum(map(count,fibers)),[s.bit_count() for s in fibers][:10])
    ms,_=balance(d,full^sum(1<<i for i in a),2)
    print([max(count(s&m) for s in fibers) for m in ms])
    print(Counter((count(s).bit_length()-1) for s in fibers))
print(TIP,A)
for z in [1,2,3,4,6,8,12,16]:inspect(A[::z])

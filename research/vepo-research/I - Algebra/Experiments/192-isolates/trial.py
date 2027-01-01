from input import *
from progress import _bits
from functools import lru_cache
G=graph(range(len(jobs)))
n=len(G)
U=sum(1<<i for i,x in enumerate(G) if x.bit_count()==n-1)
A=((1<<n)-1)^U
print(n,U.bit_count())
calls=0
for caps in ((256,128,128,64),(256,256,128,32)):
    @lru_cache(50000)
    def ac(s):
        if not s:return 1
        bit=s&-s
        return ac(s^bit)+ac(s&G[bit.bit_length()-1])
    lanes=[A,0,0,0]
    scales=[(256//c)**2 for c in caps]
    for t in range(300):
        prices=[ac(s) for s in lanes]
        if all(x<=c for x,c in zip(prices,caps)):
            print(caps,t,prices,calls,lanes,flush=True)
            quit()
        if calls+735>249320:break
        best=(0,)
        for j,s in enumerate(lanes):
            for i in _bits(s):
                old=((prices[j]-ac(G[i]&s))**2-prices[j]**2)*scales[j]
                for k,u in enumerate(lanes):
                    if k==j:continue
                    calls+=1
                    new=((prices[k]+ac(G[i]&u))**2-prices[k]**2)*scales[k]
                    best=min(best,(old+new,i,j,k))
        if best==(0,):break
        _,i,j,k=best
        lanes[j]^=1<<i
        lanes[k]|=1<<i
    print(caps,t,prices,calls,lanes,flush=True)

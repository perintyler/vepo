from input import *
from progress import _bits
from functools import lru_cache
G=graph(range(len(jobs)))
n=len(G)
U=sum(1<<i for i,x in enumerate(G) if x.bit_count()==n-1)
A=((1<<n)-1)^U
print(n,U.bit_count())
calls=0
for caps in ((16,256,256),(32,128,256),(64,64,256),(64,128,128),(16,256,256,256),(32,128,256,256),(64,64,256,256),(128,)*4):
    for r in (1,2):
        @lru_cache(50000)
        def ac(s):
            if not s:return 1
            bit=s&-s
            return ac(s^bit)+ac(s&G[bit.bit_length()-1])
        lanes=[A]+[0]*(len(caps)-1)
        scales=[(256//c)**r for c in caps]
        for t in range(300):
            prices=[ac(s) for s in lanes]
            best=(0,)
            for j,s in enumerate(lanes):
                if not s:continue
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
            if calls>750000:break
        print(caps,r,t,prices,calls,flush=True)
        if calls>750000:quit()

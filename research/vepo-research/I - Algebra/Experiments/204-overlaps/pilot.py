from input import *
from overlaps import profiles,graph,bounds
n=len(d)
for blocks in [2,3,4,5,6,8]:
    a=sum(1<<i for i in range(n) if (i*blocks//n)%2==0)
    keys=profiles(d,a)
    print(blocks,len(keys),flush=True)
    if len(keys)>2000:break
    z=bounds(graph(keys))
    print(len(z.clique),max(z.colors)+1,flush=True)

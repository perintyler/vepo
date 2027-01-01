from optimize import solve,stages,wave
from itertools import product
import sys
print(sys.version)
work=0
for dims in [(2,2,2),(3,2,4),(2,3,2,2),(4,4,2),(2,2,2,2,2,2),(3,3,3),(1,2,1,3,1)]:
    layers=[]
    n=0
    for d in dims:
        layers.append(list(range(n,n+d)))
        n+=d
    a=stages(layers)
    for r in range(1,len(a)+1):
        if work+(1<<n)*solve(a,r)[0]>2700000:break
        peak=0
        for mask in range(1<<n):
            state={}
            total=0
            for t in reversed(range(1,r+1)):
                batch=wave(layers,state,n,t)
                total+=len(batch)
                assert total<=solve(a,r)[0],(dims,r,mask,total,state,batch)
                for Q in batch:
                    work+=1
                    for layer,x in zip(layers,Q,strict=True):
                        i=layer[x]
                        if mask>>i&1:state[i]='bad';break
                        state[i]=None
                    else:state[n]=None
            for layer in layers:
                assert all(i in state for i in layer),(dims,r,mask,layer,state)
                if all(state[i] for i in layer):break
            else:assert n in state
            peak=max(peak,total)
        print(dims,r,peak,solve(a,r),work)
        assert peak==solve(a,r)[0]

